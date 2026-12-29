def _create_event(client, name='All Hands Chaos', host='Boss', team_count=3):
    res = client.post(
        '/api/events',
        json={'name': name, 'host_nickname': host, 'team_count': team_count},
    )
    assert res.status_code == 201, res.text
    return res.json()


def _join_player(client, room_code, nickname):
    res = client.post(
        '/api/events/join',
        json={'room_code': room_code, 'nickname': nickname},
    )
    return res


def test_event_creation_and_join_validation(client):
    created = _create_event(client)
    room_code = created['event']['room_code']
    assert len(room_code) == 6
    assert room_code.isdigit()

    # Valid join
    join_res = _join_player(client, room_code, 'Alice')
    assert join_res.status_code == 201
    assert join_res.json()['player']['nickname'] == 'Alice'
    assert len(join_res.json()['session_token']) > 20

    # Invalid room code (non-existent)
    bad_room = _join_player(client, '000000' if room_code != '000000' else '999999', 'Bob')
    assert bad_room.status_code == 404

    # Invalid room code format
    bad_fmt = _join_player(client, 'ABC', 'Bob')
    assert bad_fmt.status_code == 422

    # Duplicate nickname in same room
    dup = _join_player(client, room_code, 'Alice')
    assert dup.status_code == 409


def test_balanced_one_time_team_allocation_and_reconnect(client):
    created = _create_event(client, team_count=3)
    room_code = created['event']['room_code']
    host_token = created['host_token']

    sessions = {}
    for i in range(10):
        r = _join_player(client, room_code, f'Player{i}')
        assert r.status_code == 201
        sessions[f'Player{i}'] = r.json()

    # Unauthorized host action rejected
    unauth = client.post(f'/api/events/{room_code}/start')
    assert unauth.status_code == 403
    wrong_auth = client.post(
        f'/api/events/{room_code}/start', headers={'X-Host-Token': 'wrong-token'}
    )
    assert wrong_auth.status_code == 403

    # Start & allocate teams once
    start_res = client.post(
        f'/api/events/{room_code}/start', headers={'X-Host-Token': host_token}
    )
    assert start_res.status_code == 200
    detail = start_res.json()
    assert detail['event']['teams_allocated'] is True
    assert len(detail['teams']) == 3

    sizes = [t['member_count'] for t in detail['teams']]
    assert sum(sizes) == 10
    assert max(sizes) - min(sizes) <= 1

    # Verify funny gaming-style names (no corporate HR/Marketing)
    team_names = {t['name'] for t in detail['teams']}
    assert team_names == {'Ctrl Freaks', 'Bug Slayers', 'Chaos Crew'}

    # Repeated allocation rejected
    repeat_res = client.post(
        f'/api/events/{room_code}/allocate-teams', headers={'X-Host-Token': host_token}
    )
    assert repeat_res.status_code == 409

    # New joins after allocation rejected
    late = _join_player(client, room_code, 'LateComer')
    assert late.status_code == 409

    # Reconnect retains original team
    p0_token = sessions['Player0']['session_token']
    reconn = client.post('/api/sessions/reconnect', json={'session_token': p0_token})
    assert reconn.status_code == 200
    p0_team = reconn.json()['player']['team_name']
    assert p0_team in team_names
    me_res = client.get('/api/sessions/me', headers={'X-Player-Token': p0_token})
    assert me_res.status_code == 200
    assert me_res.json()['player']['team_name'] == p0_team


def test_save_the_launch_and_room_isolation(client):
    ev1 = _create_event(client, name='Room One', team_count=2)
    ev2 = _create_event(client, name='Room Two', team_count=2)
    rc1, ht1 = ev1['event']['room_code'], ev1['host_token']
    rc2 = ev2['event']['room_code']

    p1 = _join_player(client, rc1, 'Dev1').json()
    p2 = _join_player(client, rc1, 'Dev2').json()
    outsider = _join_player(client, rc2, 'Outsider').json()

    client.post(f'/api/events/{rc1}/start', headers={'X-Host-Token': ht1})
    rnd = client.post(
        f'/api/events/{rc1}/rounds/start',
        headers={'X-Host-Token': ht1},
        json={'mode': 'save_the_launch', 'duration_seconds': 60},
    ).json()
    round_id = rnd['id']

    # Private clues exist per player, room isolation enforced for outsider
    me1 = client.get(f'/api/rounds/{round_id}/me', headers={'X-Player-Token': p1['session_token']})
    assert me1.status_code == 200
    assert me1.json()['private_clue']

    cross_room = client.get(
        f'/api/rounds/{round_id}/me', headers={'X-Player-Token': outsider['session_token']}
    )
    assert cross_room.status_code == 403

    # Look up correct answer from mission via seeded options or submit one correct & check score
    # Submit from p1 with first option or exact match: test both duplicate team rejection & scoring
    from app.database.session import SessionLocal
    from app.models import GameRound

    db = SessionLocal()
    try:
        gr = db.query(GameRound).filter(GameRound.id == round_id).first()
        correct_answer = gr.mission.correct_answer
    finally:
        db.close()

    sub_ok = client.post(
        f'/api/rounds/{round_id}/submit',
        headers={'X-Player-Token': p1['session_token']},
        json={'content': correct_answer},
    )
    assert sub_ok.status_code == 201

    # Same player's duplicate submission rejected
    sub_dup = client.post(
        f'/api/rounds/{round_id}/submit',
        headers={'X-Player-Token': p1['session_token']},
        json={'content': correct_answer},
    )
    assert sub_dup.status_code == 409

    # p2 on other team submits wrong answer
    sub_p2 = client.post(
        f'/api/rounds/{round_id}/submit',
        headers={'X-Player-Token': p2['session_token']},
        json={'content': 'Wrong answer'},
    )
    assert sub_p2.status_code == 201

    end_res = client.post(
        f'/api/events/{rc1}/rounds/{round_id}/end',
        headers={'X-Host-Token': ht1},
    )
    assert end_res.status_code == 200
    awards = end_res.json()['score_awards']
    # Winning team earned +100 + +30 fastest bonus
    assert sum(a['points'] for a in awards) == 130


def test_who_did_it_meme_mayhem_and_chaos_wheel_scoring(client):
    ev = _create_event(client, team_count=2)
    rc, ht = ev['event']['room_code'], ev['host_token']

    players = [_join_player(client, rc, f'Crew{i}').json() for i in range(4)]
    client.post(f'/api/events/{rc}/start', headers={'X-Host-Token': ht})

    # MODE 2: WHO DID IT
    r2 = client.post(
        f'/api/events/{rc}/rounds/start',
        headers={'X-Host-Token': ht},
        json={'mode': 'who_did_it', 'duration_seconds': 60},
    ).json()
    r2_id = r2['id']

    # Public state must NEVER reveal is_chaos_agent
    assert all('is_chaos_agent' not in s for s in r2['suspects'])

    # Find agent privately via /me endpoint for test verification
    agent_player = None
    detective_players = []
    for p in players:
        state = client.get(
            f'/api/rounds/{r2_id}/me', headers={'X-Player-Token': p['session_token']}
        ).json()
        if state['is_chaos_agent']:
            agent_player = p
        else:
            detective_players.append(p)
    assert agent_player is not None

    # Self-vote rejected
    self_vote = client.post(
        f'/api/rounds/{r2_id}/vote',
        headers={'X-Player-Token': detective_players[0]['session_token']},
        json={'target_player_id': detective_players[0]['player']['id']},
    )
    assert self_vote.status_code == 400

    # Detectives vote for Chaos Agent
    for det in detective_players:
        v = client.post(
            f'/api/rounds/{r2_id}/vote',
            headers={'X-Player-Token': det['session_token']},
            json={'target_player_id': agent_player['player']['id']},
        )
        assert v.status_code == 201

    # Duplicate vote rejected
    dup_v = client.post(
        f'/api/rounds/{r2_id}/vote',
        headers={'X-Player-Token': detective_players[0]['session_token']},
        json={'target_player_id': agent_player['player']['id']},
    )
    assert dup_v.status_code == 409

    r2_end = client.post(
        f'/api/events/{rc}/rounds/{r2_id}/end', headers={'X-Host-Token': ht}
    ).json()
    assert len(r2_end['revealed_chaos_agents']) == 1
    assert sum(a['points'] for a in r2_end['score_awards']) == 40 * len(detective_players)

    # MODE 3: MEME MAYHEM
    r3 = client.post(
        f'/api/events/{rc}/rounds/start',
        headers={'X-Host-Token': ht},
        json={'mode': 'meme_mayhem', 'duration_seconds': 60},
    ).json()
    r3_id = r3['id']

    for idx, p in enumerate(players):
        s = client.post(
            f'/api/rounds/{r3_id}/submit',
            headers={'X-Player-Token': p['session_token']},
            json={'content': f'Caption {idx}'},
        )
        assert s.status_code == 201

    voting_state = client.post(
        f'/api/events/{rc}/rounds/{r3_id}/voting', headers={'X-Host-Token': ht}
    ).json()
    subs = voting_state['anonymous_submissions']
    assert len(subs) == 4

    # Prevent voting for own caption
    own_sub = next(s for s in subs if s['content'] == 'Caption 0')
    bad_self_vote = client.post(
        f'/api/rounds/{r3_id}/vote',
        headers={'X-Player-Token': players[0]['session_token']},
        json={'target_submission_id': own_sub['submission_id']},
    )
    assert bad_self_vote.status_code == 400

    # Other 3 players vote for Caption 0
    for p in players[1:]:
        ok_v = client.post(
            f'/api/rounds/{r3_id}/vote',
            headers={'X-Player-Token': p['session_token']},
            json={'target_submission_id': own_sub['submission_id']},
        )
        assert ok_v.status_code == 201

    r3_end = client.post(
        f'/api/events/{rc}/rounds/{r3_id}/end', headers={'X-Host-Token': ht}
    ).json()
    assert len(r3_end['winning_submissions']) == 1
    assert r3_end['score_awards'][0]['points'] == 50

    # MODE 4: CHAOS WHEEL
    r4 = client.post(
        f'/api/events/{rc}/rounds/start',
        headers={'X-Host-Token': ht},
        json={'mode': 'chaos_wheel', 'duration_seconds': 60},
    ).json()
    r4_id = r4['id']
    for p in players[:2]:
        client.post(
            f'/api/rounds/{r4_id}/submit',
            headers={'X-Player-Token': p['session_token']},
            json={'content': '💻🔥☕🤡'},
        )
    r4_end = client.post(
        f'/api/events/{rc}/rounds/{r4_id}/end', headers={'X-Host-Token': ht}
    ).json()
    assert sum(a['points'] for a in r4_end['score_awards']) == 60

    # Final leaderboard verification
    lb = client.get(f'/api/events/{rc}/leaderboard').json()
    assert len(lb['team_scores']) == 2
    assert len(lb['player_scores']) == 4
    assert len(lb['round_breakdown']) == 3


def test_websocket_connection_and_heartbeat(client):
    ev = _create_event(client, team_count=2)
    rc, ht = ev['event']['room_code'], ev['host_token']
    p1 = _join_player(client, rc, 'WSUser').json()

    with client.websocket_connect(f'/ws/{rc}?role=host&token={ht}') as host_ws:
        hello = host_ws.receive_json()
        assert hello['type'] == 'connected'
        assert hello['role'] == 'host'

        with client.websocket_connect(
            f"/ws/{rc}?role=player&token={p1['session_token']}"
        ) as player_ws:
            # Host receives lobby_updated broadcast when player connects
            lobby_msg = host_ws.receive_json()
            assert lobby_msg['type'] == 'lobby_updated'

            # Player receives lobby_updated + connected ack
            msg_a = player_ws.receive_json()
            msg_b = player_ws.receive_json()
            types = {msg_a['type'], msg_b['type']}
            assert 'connected' in types

            player_ws.send_json({'type': 'ping'})
            pong = player_ws.receive_json()
            assert pong['type'] == 'pong'
