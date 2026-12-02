NDefines.NGame.START_DATE = "2000.1.1.12"
NDefines.NGame.END_DATE = "2050.1.1.1"

-- ===== 電力システム（energy-design.md、概念方式） =====
-- バニラのエネルギー（石炭）は使わない。工場のエネルギー需要を0にすると、工場は常に「電力あり」の出力で動く。
-- 電力は ma_energy_effects.txt で発電所から自前で計算し、不足分の罰則は動的modifier ma_energy_power で出す
NDefines.NProduction.BASE_ENERGY_COST = 0.0
NDefines.NProduction.ENERGY_SCALING_COST_BY_FACTORY_COUNT = 0.0
NDefines.NProduction.ENERGY_COST_CAP = 0.0
-- 資源ごとのAIの輸入条件（oil, aluminium, rubber, tungsten, steel, chromium, coal, ma_gas）
NDefines.NAI.MIN_FACTORIES_TO_WANT_TO_IMPORT = { 0, 0, 0, 0, 0, 0, 0, 0 }
