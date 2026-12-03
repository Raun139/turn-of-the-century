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

-- ===== 諜報機関（AIのアップグレード頻度） =====
-- バニラの式：AGENCY_AI_BASE_NUM_FACTORIES <= 民需工場 - アップグレード数 × AGENCY_AI_PER_UPGRADE_FACTORIES ならアップグレードする
-- バニラ（25 / 6）は1936年の工場数向け。2000年は工場が多く、アメリカ（民需約135）は約18回分の余裕があり、
-- 民需5つを使うアップグレード（30日）をほぼずっと続けていた。工場数の規模に合わせて上げる
NDefines.NOperatives.AGENCY_AI_BASE_NUM_FACTORIES = 80.0
NDefines.NOperatives.AGENCY_AI_PER_UPGRADE_FACTORIES = 20.0

-- ===== 義勇軍 =====
-- バニラは30師団以上で義勇軍を送れる（1936年の大軍向け）。2000年は各国の師団が少なく、イギリス（12師団）も送れなかったので下げる
NDefines.NDiplomacy.VOLUNTEERS_DIVISIONS_REQUIRED = 10
