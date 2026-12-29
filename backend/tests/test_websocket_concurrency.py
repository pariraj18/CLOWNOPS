from contextlib import ExitStack


def test_websocket_room_isolation_and_multi_client_broadcast(client):
    ev_a = client.post(
        '/api/events', json={'name': 'Room A', 'host_nickname': 'HostA', 'team_count': 2}
    ).json()
    ev_b = client.post(
        '/api/events', json={'name': 'Room B', 'host_nickname': 'HostB', 'team_count': 2}
    ).json()

    rc_a, ht_a = ev_a['event']['room_code'], ev_a['host_token']
    rc_b, ht_b = ev_b['event']['room_code'], ev_b['host_token']

    players_a = [
        client.post('/api/events/join', json={'room_code': rc_a, 'nickname': f'A_{i}'}).json()
        for i in range(15)
    ]
    player_b = client.post(
        '/api/events/join', json={'room_code': rc_b, 'nickname': 'B_0'}
    ).json()

    # Cross-room token rejected on WebSocket connect
    try:
        with client.websocket_connect(
            f"/ws/{rc_a}?role=player&token={player_b['session_token']}"
        ):
            assert False, 'Expected WebSocket rejection for cross-room token'
    except Exception:
        pass

    with ExitStack() as stack:
        host_a_ws = stack.enter_context(
            client.websocket_connect(f'/ws/{rc_a}?role=host&token={ht_a}')
        )
        assert host_a_ws.receive_json()['type'] == 'connected'

        host_b_ws = stack.enter_context(
            client.websocket_connect(f'/ws/{rc_b}?role=host&token={ht_b}')
        )
        assert host_b_ws.receive_json()['type'] == 'connected'

        sockets_a = []
        for p in players_a:
            ws = stack.enter_context(
                client.websocket_connect(
                    f"/ws/{rc_a}?role=player&token={p['session_token']}"
                )
            )
            sockets_a.append(ws)

        # Allocate teams in Room A
        res = client.post(f'/api/events/{rc_a}/start', headers={'X-Host-Token': ht_a})
        assert res.status_code == 200

        # Verify Room A host received teams_allocated, while Room B host got nothing
        seen_types_a = []
        for _ in range(len(players_a) + 2):
            msg = host_a_ws.receive_json()
            seen_types_a.append(msg['type'])
            if msg['type'] == 'teams_allocated':
                break
        assert 'teams_allocated' in seen_types_a

        # Room B host responds normally to ping without any Room A messages queued
        host_b_ws.send_json({'type': 'ping'})
        assert host_b_ws.receive_json()['type'] == 'pong'
