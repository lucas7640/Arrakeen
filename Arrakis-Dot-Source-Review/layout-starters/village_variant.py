from random import Random

def village_variant(map_seed, site_id, kit):
    rng = Random(f'{map_seed}:{site_id}')
    return {
        'kit': kit,                         # Chosen for terrain and road role
        'roofs': [rng.choice(('flat', 'stepped', 'terrace')) for _ in range(6)],
        'shade': rng.choice(('linen', 'ochre', 'none')),
        'prop_density': rng.uniform(0.45, 0.85),
        'clay_tone': rng.choice(('sand', 'warm', 'muted')),
    }
