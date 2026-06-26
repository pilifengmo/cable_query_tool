# 电线电缆阻抗截面查询工具

## 文件说明

### 网页版查询工具
- `cable_query.html` — 主查询页面（浏览器打开即可使用）
- `db_civil_flat.json` — 工民建工程电缆数据库（网页自动加载）
- `db_substation_flat.json` — 变配电工程电缆数据库（网页自动加载）

### 原始数据文件（如需二次开发）
- `db_civil.json` — 工民建原始结构化数据（73KB）
- `db_substation.json` — 变配电原始结构化数据（47KB）

### 表格版查询工具
- `cable_csvs/civil_cables.csv` — 工民建电缆数据表（Excel/CSV）
- `cable_csvs/substation_cables.csv` — 变配电电缆数据表（Excel/CSV）

## 使用方法

### 网页版
1. 将 `cable_query.html`、`db_civil_flat.json`、`db_substation_flat.json` 放在同一目录
2. 用浏览器打开 `cable_query.html`
3. 选择查询模式（工民建工程 / 变配电工程）
4. 按分类/电压等级/型号/截面等条件筛选
5. 查看结果表格，可使用底部阻抗计算器

### 表格版
CSV文件用Excel或WPS打开，UTF-8 BOM编码，中文正常显示。

## 数据范围

### 工民建工程
- **低压电线**: BV(1~4芯), BVR, BYJ, WDZ-BYJ, NH-BV, ZR-BV（含防火等级）
- **低压电缆**: YJV, YJV22, YJV32, VV, VV22, ZRVV(1~4+1芯), ZRVV22, NHVV, NHVV22（0.6/1kV）
- **低压电缆(YJV系)**: YJV, YJV22, WDZ-YJY, WDZN-YJY, ZR-YJV, NH-YJV（0.6/1kV,含铝芯）
- **中压电缆**: YJV, YJV22, YJLV, NH-YJV, WDZ-YJY（8.7/15kV）
- **控制电缆**: KVV, KVVP, KVV22, DJYPVP

### 变配电工程（9个电压等级）
- 500kV(LGJ, YJLW02) | 330kV(LGJ, YJLW02) | 220kV(LGJ, YJLW02)
- 110kV(YJLW02, LGJ) | 66kV(YJLW02, YJV, YJV22)
- 35kV(YJV, YJLV, YJV22, LGJ等) | 20kV(YJV, YJV22)
- 10kV(YJV, YJV22, YJLV, JKLYJ等) | 6kV(YJV, YJV22, YJLV, YJLV22)

## 参数包括
- 20℃直流电阻 | 90℃交流电阻 | 感抗(XL) | 电容
- 载流量（空气/土壤） | 外径 | 短路电流
- 载流量修正系数 | 经济电流密度 | 热稳定K值

## 技术依据
GB 50217-2018, GB/T 12706-2020, GB/T 11017-2024, 
GB/T 22078-2008, GB/T 19666-2019, GB 50016-2018 等
