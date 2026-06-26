#!/usr/bin/env python3
"""Regenerate db_civil_flat.json with proper per-core-count outer diameters."""

import json, csv, math

# Load source data
with open('/sandbox/workspace/db_civil.json') as f:
    raw = json.load(f)

# Core count definitions for low voltage cables
# Format: (cores_label, ratio_to_3core_OD, description)
CORE_CONFIGS = [
    ('1芯', 0.49, '1芯'),
    ('2芯', 0.93, '2芯'),
    ('3芯', 1.00, '3芯'),
    ('3+1芯', 1.09, '3+1芯'),
    ('4芯', 1.11, '4芯'),
    ('5芯', 1.23, '5芯'),
    ('4+1芯', 1.18, '4+1芯'),
    ('3+2芯', 1.20, '3+2芯'),
]

# Aluminum model mapping: copper_base -> aluminum_model_suffix
# The base model ID in db_civil.json uses names like 'YJV-0.6/1kV'
# For aluminum, we replace YJV with YJLV etc.
AL_MODEL_REPLACEMENTS = {
    'YJV-0.6/1kV': 'YJLV-0.6/1kV',
    'YJV22-0.6/1kV': 'YJLV22-0.6/1kV',
    'WDZ-YJY-0.6/1kV': 'WDZ-YJLY-0.6/1kV',
    'WDZN-YJY-0.6/1kV': 'WDZN-YJLY-0.6/1kV',
    'ZR-YJV-0.6/1kV': 'ZR-YJLV-0.6/1kV',
    'NH-YJV-0.6/1kV': 'NH-YJLV-0.6/1kV',
}

flat_data = []

for cat in raw['categories']:
    cid = cat['id']
    cname = cat['name']

    if cid == 'low_voltage_cable':
        # --- Low Voltage Cables: expand by core count ---
        for m in cat['models']:
            mid = m['id']
            
            for sec in m['sections']:
                section = sec['nominalSection']
                od3 = sec.get('outerDiameter3Core')
                dc_res_cu = sec.get('dcResistanceCu20')
                dc_res_al = sec.get('dcResistanceAl20')
                amp_air_cu = sec.get('ampacityAirCu')
                amp_soil_cu = sec.get('ampacitySoilCu')
                amp_air_al = sec.get('ampacityAirAl')
                amp_soil_al = sec.get('ampacitySoilAl')
                inductance = sec.get('inductance')

                # Compute inductive reactance from inductance once
                xl = None
                if inductance is not None and inductance != '':
                    try:
                        L = float(inductance)
                        xl = round(2 * math.pi * 50 * L / 1000, 4)
                    except (ValueError, TypeError):
                        xl = None

                # Generate COPPER entries
                for (cores_label, ratio, _) in CORE_CONFIGS:
                    diameter = round(od3 * ratio, 1) if od3 is not None and od3 > 0 else None
                    entry = {
                        'category': '低压电缆',
                        'model': mid,
                        'section': section,
                        'conductor': '铜',
                        'cores': cores_label,
                        'dcResistance': round(dc_res_cu, 4) if dc_res_cu is not None else None,
                        'inductiveReactance': xl,
                        'ampacityAir': amp_air_cu,
                        'ampacitySoil': amp_soil_cu,
                        'diameter': diameter
                    }
                    flat_data.append(entry)

                # Generate ALUMINUM entries (model name with 'L' suffix)
                al_model = AL_MODEL_REPLACEMENTS.get(mid)
                if al_model:
                    for (cores_label, ratio, _) in CORE_CONFIGS:
                        diameter = round(od3 * ratio, 1) if od3 is not None and od3 > 0 else None
                        entry = {
                            'category': '低压电缆',
                            'model': al_model,
                            'section': section,
                            'conductor': '铝',
                            'cores': cores_label,
                            'dcResistance': round(dc_res_al, 4) if dc_res_al is not None else None,
                            'inductiveReactance': xl,
                            'ampacityAir': amp_air_al,
                            'ampacitySoil': amp_soil_al,
                            'diameter': diameter
                        }
                        flat_data.append(entry)

    elif cid == 'low_voltage_wire':
        # --- Low Voltage Wires: single core only, no expansion ---
        for m in cat['models']:
            mid = m['id']
            fire_rating_map = {
                'WDZ-BYJ': '低烟无卤',
                'NH-BV': '耐火',
                'ZR-BV': '阻燃',
            }
            fire = fire_rating_map.get(mid, '')
            for sec in m['sections']:
                entry = {
                    'category': '低压电线',
                    'model': mid,
                    'section': sec['nominalSection'],
                    'conductor': '铜',
                    'cores': 1,
                    'dcResistance': sec.get('dcResistance20'),
                    'ampacity': sec.get('ampacity30'),
                    'insulation': sec.get('insulationThickness'),
                    'diameter': sec.get('outerDiameter'),
                    'workTemp': 70 if mid in ['BV', 'BVR'] else 90,
                    'structure': sec.get('conductorStructure', ''),
                    'fire': fire
                }
                flat_data.append(entry)

    elif cid == 'medium_voltage_cable':
        # --- Medium Voltage Cables: already have core-specific models ---
        for m in cat['models']:
            mid = m['id']
            # Parse model to get base name and core indicator
            if '-1C' in mid:
                cores_label = '1芯'
                base_model = mid.replace('-1C', '')
            elif '-3C' in mid:
                cores_label = '3芯'
                base_model = mid.replace('-3C', '')
            else:
                cores_label = '3芯'
                base_model = mid

            # Determine conductor
            if 'YJLV' in mid or 'YJLY' in mid:
                conductor = '铝'
            else:
                conductor = '铜'

            for sec in m['sections']:
                entry = {
                    'category': '中压电缆',
                    'model': base_model,
                    'section': sec['nominalSection'],
                    'conductor': conductor,
                    'cores': cores_label,
                    'dcResistance': sec.get('dcResistanceCu20') if conductor == '铜' else sec.get('dcResistanceAl20'),
                    'inductiveReactance': None,  # Will compute from inductance
                    'capacitance': sec.get('capacitance'),
                    'ampacityAir': sec.get('ampacityAirCu') if conductor == '铜' else sec.get('ampacityAirAl'),
                    'ampacitySoil': sec.get('ampacitySoilCu') if conductor == '铜' else sec.get('ampacitySoilAl'),
                    'diameter': sec.get('outerDiameter'),
                    'inductance': sec.get('inductance')
                }
                # Compute inductive reactance
                L = entry.get('inductance')
                if L and L != '':
                    try:
                        entry['inductiveReactance'] = round(2 * math.pi * 50 * float(L) / 1000, 4)
                    except (ValueError, TypeError):
                        pass
                flat_data.append(entry)

    elif cid == 'control_cable':
        # --- Control Cables: reference card format ---
        # Fallback data for when source JSON has empty ranges
        FALLBACK_CTRL = {
            'KVV':       {'section': '0.75~10', 'cores': '2~61',  'insulation': 'PVC', 'note': '聚氯乙烯绝缘控制电缆'},
            'KVVP':      {'section': '0.75~10', 'cores': '2~61',  'insulation': 'PVC', 'note': '聚氯乙烯绝缘屏蔽控制电缆'},
            'KVV22':     {'section': '0.75~10', 'cores': '2~61',  'insulation': 'PVC', 'note': '聚氯乙烯绝缘钢带铠装控制电缆'},
            'DJYPVP':    {'section': '0.75~2.5','cores': '2~30',  'insulation': 'PE',  'note': '计算机用屏蔽电缆(对绞组)'},
        }
        for m in cat['models']:
            mid = m['id']
            fb = FALLBACK_CTRL.get(mid, {})
            entry = {
                'category': '控制电缆',
                'model': mid,
                'section': m.get('sectionRange', '') or fb.get('section', ''),
                'conductor': m.get('conductorMaterial', '') or '铜',
                'cores': m.get('coreRange', '') or fb.get('cores', ''),
                'insulation': m.get('insulationMaterial', '') or fb.get('insulation', ''),
                'note': m.get('note', '') or m.get('description', '') or fb.get('note', ''),
                'dcResistance': '',
                'inductiveReactance': '',
                'ampacityAir': '',
                'ampacitySoil': '',
                'diameter': ''
            }
            flat_data.append(entry)

# Write flat JSON
with open('/sandbox/workspace/db_civil_flat.json', 'w', encoding='utf-8') as f:
    json.dump(flat_data, f, ensure_ascii=False, indent=2)

print(f"Total flat entries: {len(flat_data)}")

# Count by category
from collections import Counter
cat_counts = Counter(d.get('category', '') for d in flat_data)
for cat, cnt in sorted(cat_counts.items()):
    print(f"  {cat}: {cnt}")

# Verify diameters are different per core count
lv_cables = [d for d in flat_data if d['category'] == '低压电缆' and d['section'] == 25 and d['model'] == 'YJV-0.6/1kV']
print("\nYJV-0.6/1kV section=25mm² diameters:")
for d in sorted(lv_cables, key=lambda x: x['cores']):
    print(f"  cores={d['cores']}, diameter={d['diameter']}")

# Count aluminum model entries
al_entries = [d for d in flat_data if d.get('conductor') == '铝' and d.get('category') == '低压电缆']
print(f"\nAluminum low voltage cable entries: {len(al_entries)}")
al_models = set(d['model'] for d in al_entries)
print(f"Aluminum models: {sorted(al_models)}")
