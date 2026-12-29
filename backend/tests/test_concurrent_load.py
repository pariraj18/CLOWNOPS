from concurrent.futures import ThreadPoolExecutor
import time


def test_105_concurrent_players_load(client):
    """Simulate 105 players joining, allocating teams, submitting concurrently, and querying leaderboard."""
    ev = client.post(
        '/api/events',
        json={'name': 'Mega 105 Load Test', 'host_nickname': 'Host', 'team_count': 6},
    ).json()
    rc = ev['event']['room_code']
    ht = ev['host_token']

    start_time = time.perf_counter()

    # Join 105 unique players
    sessions = []
    for i in range(105):
        r = client.post('/api/events/join', json={'room_code': rc, 'nickname': f'LoadP_{i:03d}'})
        assert r.status_code == 201, f'Failed join at {i}: {r.text}'
        sessions.append(r.json())

    # Allocate 6 balanced teams
    alloc = client.post(f'/api/events/{rc}/start', headers={'X-Host-Token': ht})
    assert alloc.status_code == 200
    teams = alloc.json()['teams']
    sizes = [t['member_count'] for t in teams]
    assert sum(sizes) == 105
    assert max(sizes) - min(sizes) <= 1  # 105 / 6 -> 18, 18, 18, 17, 17, 17

    # Launch Chaos Wheel round and submit 105 responses concurrently across worker threads
    rnd = client.post(
        f'/api/events/{rc}/rounds/start',
        headers={'X-Host-Token': ht},
        json={'mode': 'chaos_wheel', 'duration_seconds': 120},
    ).json()
    rid = rnd['id']

    def _submit_one(idx_and_sess):
        idx, s = idx_and_sess
        return client.post(
            f'/api/rounds/{rid}/submit',
            headers={'X-Player-Token': s['session_token']},
            json={'content': f'Chaos response {idx}'},
        )

    with ThreadPoolExecutor(max_workers=16) as pool:
        responses = list(pool.map(_submit_one, enumerate(sessions)))

    for resp in responses:
        assert resp.status_code == 201, resp.text

    end_res = client.post(f'/api/events/{rc}/rounds/{rid}/end', headers={'X-Host-Token': ht})
    assert end_res.status_code == 200
    assert len(end_res.json()['score_awards']) == 105

    lb = client.get(f'/api/events/{rc}/leaderboard').json()
    assert len(lb['player_scores']) == 105
    elapsed = time.perf_counter() - start_time
    assert elapsed < 30.0
