---
name: middle-power-classifier
description: 用於將各國與領土歸類至六級中等強權架構（SP、MP1_MAJOR、MP2_PRINCIPAL、MP3_CRITICAL、ROW_SOVEREIGN、TERRITORY）的操作編碼手冊（v1.2），並納入具國際關係（IR）理論基礎的能動性與秩序取向維度。
---

# 中等強權分類編碼手冊（`v1.2`）

## 1. 目的與理論基礎
本編碼手冊將整合後的美國中央情報局《世界概況》（CIA World Factbook）資料集（`data/external/country-code-factbook.csv`）中約 261 個實體，劃分為**單一主要結構層級**與**正交的行為及關係維度**。本架構調和了位置／地緣經濟指標（Farrell & Newman 的武器化互賴理論；海上交通線〔SLOCs〕）與行為面中等強權理論（Cooper、Higgott & Nossal 的利基外交；Jordaan 的傳統型與新興型中等強權二分法）。

---

## 2. 逐步主要層級決策樹

請嚴格按照**步驟 1 至步驟 6** 的順序評估每一個實體，並於符合的第一條規則處停止：

### 步驟 1：非國家與主權篩選（決定性條件）
1. **`entity_type` 是否屬於 `{"ocean", "aggregate", "supranational"}`？**（例如：`World`、`European Union`、各大洋）
   - **是** → 歸類為 **`AGGREGATE`（聚合體）**。
2. **`is_independent` 是否為 `"Yes"`？**
   - **否**（例如：`Part of FR`、`Territory of US`、`SAR of CN`、具爭議的非主權領土） → 歸類為 **`TERRITORY`（非獨立領土）**。
   - **是** → 進入步驟 2。

### 步驟 2：超級強權（`SP` / 超級強權）
- **規則：** 該國是否在全球名目／購買力平價（PPP）GDP（占全球份額 >15%）、戰略核三位一體／全球投射能力，以及全球規則制定方面，具備全面的兩極體系主導地位？
  - **是** → 歸類為 **`SP`**（`USA`、`CHN`）。

### 步驟 3：中「上」強權（`MP1_MAJOR` / 中「上」強權）
- **規則：** 該國是否為規模低於超級強權的傳統大國，並透過**聯合國安理會常任理事國（UNSC P5）核威懾**（`GBR`、`FRA`、`RUS`）或**頂尖 G7 工業／金融／規範性國策能力**（`DEU`、`JPN`）發揮體系支柱作用？
  - **是** → 歸類為 **`MP1_MAJOR`**。
  - *邊界說明：* 排除 `ITA`（因其影響力主要集中於歐洲／地中海區域範圍，且缺乏核武或前三大的體系規模，故歸類於 `MP2_PRINCIPAL`）。

### 步驟 4：中「地」強權（`MP2_PRINCIPAL` / 中「地」強權）
- **規則（量化與制度性護欄）：** 在 `SP` 與 `MP1` 之外，該主權國家是否符合以下**任一**條件？
  1. **G20 主權核心國：** G20 正式主權成員國（`ARG`、`AUS`、`BRA`、`CAN`、`IND`、`IDN`、`ITA`、`KOR`、`MEX`、`SAU`、`ZAF`、`TUR`）。
  2. **全球前 20 規模與區域核心同級國：** 名目或 PPP GDP 位居**全球前 25 名**，且扮演主要區域軍事／工業核心或常態性 G20 層級參與國角色（`POL`、`ESP`）。
  - **是** → 歸類為 **`MP2_PRINCIPAL`**。

### 步驟 5：中「關」強權（`MP3_CRITICAL` / 中「關」強權）
- **規則：** 對於未符合步驟 2 至 4 的主權國家，該國是否透過符合以下**至少一項**功能性機制，發揮遠超其總體規模的關鍵影響力？
  1. **`Frontline_Flashpoint`（前線熱點）：** 其安全或政權存亡將直接引發超級強權介入或體系性危機的前線地緣政治國家（`TWN`、`ISR`、`UKR`、`PRK`、`IRN`）。
  2. **`Critical Domain / SLOC Chokepoint Hub`（關鍵領域／海上交通線咽喉樞紐）：** 對全球關鍵供應鏈（如先進半導體、ASML 微影設備）、海上交通線海峽／運河（麻六甲海峽、蘇伊士運河、丹麥海峽）、全球金融／數據路由，或超大型主權財富基金擁有壟斷性或守門人控制權（`SGP`、`NLD`、`IRL`、`SWE`、`NOR`、`FIN`、`ARE`、`QAT`、`EGY`、`CHE`、`DNK`）。
  3. **`Emerging Strategic / Supply-Chain Node`（新興戰略／供應鏈節點）：** 正積極重塑區域供應鏈或大陸過境走廊的高成長人口或資源核心國（`VNM`、`PHL`、`NGA`、`KEN`、`COL`、`KAZ`）。
  - **是** → 歸類為 **`MP3_CRITICAL`**。

### 步驟 6：一般主權國家（`ROW_SOVEREIGN` / 一般主權國家）
- **規則：** 所有未符合步驟 2 至 5 的其餘主權國家（`is_independent == "Yes"`）。
  - **是** → 歸類為 **`ROW_SOVEREIGN`**。
  - *觀察名單標記：* 針對接近 `MP3` 門檻的國家（例如：`PAK`、`THA`、`MYS`、`UZB`、`CHL`、`DZA`、`OMN`），請將 `sub_category` 設為 `"MP3_Watchlist"`，並於 `reviewer_notes` 中記錄其限制因素。

---

## 3. 正交分析維度（所有主權國家皆須填寫）

為避免將被動的地緣政治顯著性與主動的外交能動性混為一談——或將現狀派與修正主義國家混淆——請同時指派以下**兩個**維度：

### 維度 A：`agency_mechanism`（權力行使機制）
* **`Autonomous_Broker`（自主斡旋者）：** 發揮積極的外交調停、多邊聯盟建構或利基規範倡議作用（例如：`SGP`、`NOR`、`QAT`、`CHE`、`AUS`、`CAN`、`BRA`）。
* **`Chokepoint_Gatekeeper`（咽喉守門人）：** 透過掌控關鍵技術壟斷、能源供應、主權財富，或海上／陸上過境走廊獲取結構性槓桿（例如：`TWN`、`NLD`、`SAU`、`ARE`、`EGY`、`KAZ`、`DNK`）。
* **`Frontline_Flashpoint`（前線熱點）：** 其體系顯著性主要由迫切的生存安全、軍事威懾或活躍衝突動態所驅動（例如：`UKR`、`PRK`、`ISR`、`IRN`）。
* **`Passive_Domicile`（被動註冊樞紐）：** 作為跨國資金與業務流動的企業、稅務或監管樞紐，但缺乏相應的自主地緣政治投射能力（例如：`IRL`）。
* **`Regional_Standard`（區域常態型）：** 具備標準的區域或地方國策能力，但不具體系性咽喉或斡旋槓桿（`ROW_SOVEREIGN` 的預設值）。

### 維度 B：`order_orientation`（Jordaan 傳統型與新興型二分法）
* **`Status_Quo_Core`（現狀核心派）：** 堅定維護既有西方／OECD／G7 自由主義制度規則的核心陣營成員（例如：`GBR`、`FRA`、`DEU`、`JPN`、`CAN`、`AUS`、`ITA`、`KOR`、`POL`、`ESP`、`NLD`、`SWE`、`NOR`、`FIN`、`DNK`、`CHE`、`IRL`、`TWN`、`ISR`、`UKR`、`PHL`、`COL`）。
* **`Hedging_Bridge`（避險橋樑派）：** 在相互競爭的兩極（`USA` 與 `CHN`/`RUS`）之間積極尋求多方結盟平衡，或倡議漸進式全球治理改革的中等強權（例如：`SGP`、`IND`、`IDN`、`BRA`、`ZAF`、`TUR`、`SAU`、`ARE`、`QAT`、`EGY`、`VNM`、`KAZ`、`NGA`、`KEN`、`MEX`、`ARG`）。
* **`Revisionist_Contester`（修正主義挑戰者）：** 透過規避制裁、核武抗命或修正主義結盟，積極挑戰美國主導的國際秩序或在該秩序之外運作的國家（例如：`CHN`、`RUS`、`IRN`、`PRK`）。
* **`Non_Applicable`（不適用）：** 適用於 `TERRITORY` 與 `AGGREGATE`。

---

## 4. 必填 CSV / JSON 輸出欄位
透過 `.scripts/01_hitl_prompt_dispatcher.py`、`.scripts/02_hitl_consensus_resolver.py` 與 `.scripts/03_merge_final_to_json.py` 產生或審閱分類結果時，請填入以下欄位：

| 欄位名稱 | 允許值／資料型別 | 說明 |
| :--- | :--- | :--- |
| `power_tier` | `SP`, `MP1_MAJOR`, `MP2_PRINCIPAL`, `MP3_CRITICAL`, `ROW_SOVEREIGN`, `TERRITORY`, `AGGREGATE` | 主要六級分類（外加聚合體）。 |
| `power_tier_zh` | `超級強權`, `中「上」強權`, `中「地」強權`, `中「關」強權`, `一般主權國家`, `非獨立領土`, `聚合體` | 繁體中文層級標籤。 |
| `sub_category` | 字串（String） | 例如：`P5 Major`、`Non-P5 Major`、`Regional + Domain`、`Frontline & Tech Chokepoint`、`SLOC & Finance Hub`、`Emerging Node`、`MP3_Watchlist`、`Dependent Territory`、`None`。 |
| `agency_mechanism` | `Autonomous_Broker`, `Chokepoint_Gatekeeper`, `Frontline_Flashpoint`, `Passive_Domicile`, `Regional_Standard`, `Non_Applicable` | 主要權力／顯著性機制。 |
| `order_orientation` | `Status_Quo_Core`, `Hedging_Bridge`, `Revisionist_Contester`, `Non_Applicable` | 對國際秩序的取向。 |
| `strategic_summary_en` | 字串（1–2 句） | 依據編碼手冊標準撰寫的精簡英文分類理由。 |
| `strategic_summary_zh` | 字串（1–2 句） | 使用專案術語（`國策能力`、`海上交通線`、`供應鏈節點`）撰寫的繁體中文摘要。 |
| `review_status` | `ai_draft`, `non_sovereign`, `unanimous`, `human_resolved` | 人機協作（HITL）審閱追蹤狀態。 |

---

## 5. AI 與人工審閱者護欄規範
1. **主權優先原則：** 切勿覆寫 `TERRITORY` 或 `AGGREGATE`。具戰略意義的海外基地／領土（`GIB`、`GUM`、`GRL`）仍維持為 `TERRITORY`，並於 `strategic_summary_en` 中註明其母國的戰略用途。
2. **CSV 優先一致性：** 分類判斷須依據 `data/external/country-code-factbook.csv` 中的 `official_name_en`、`factbook_name`、`ISO3166-1-Alpha-3`、`gec_code`、`Region Name`、`Sub-region Name` 與 `is_independent`，並結合既有的國際關係事實。
3. **審慎晉升 `MP3`：** 若無明確的全球咽喉、前線熱點或新興供應鏈節點機制，切勿將非種子名單國家晉升為 `MP3_CRITICAL`。
