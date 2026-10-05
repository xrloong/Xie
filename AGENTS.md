# AGENTS.md

## 概觀

寫（Xie）是一個用於描繪字形的 Python 3 函式庫，目前著重於以逐筆劃方式描述漢字字形。唯一的執行期相依套件是 numpy。識別字自由混用英文與中文（例如 `StrokePathGenerator_橫折鉤`）；筆劃類型名稱皆為中文筆劃名。程式碼以 tab 縮排。

## 常用指令

本套件採用 src layout，因此必須先安裝（editable 模式）測試才能匯入 `xie`。使用 uv 管理依賴，執行方式：

```sh
# 同步依賴（含 dev 群組）並安裝 editable 套件
uv sync --group dev

# 執行所有測試（unittest 風格，透過 pytest 執行）
uv run --group dev pytest tests/

# 執行單一測試檔 / 單一測試
uv run --group dev pytest tests/factory.py
uv run --group dev pytest tests/factory.py -k testName
```

若已有裝好 pytest/numpy 且以 editable 模式安裝本套件的 venv，直接執行 `pytest tests/` 即可。注意 `pytest.ini` 設定了 `python_files = *.py` —— `tests/` 下的測試檔沒有 `test_` 前綴（例如 `tests/factory.py`、`tests/shape.py`）。

套件的 metadata 與依賴全部在 `pyproject.toml`（hatchling backend，wheel 只打包 `src/xie`）；`uv.lock` 鎖定所有相依版本。dev 群組只有 pytest，各 GUI/字型後端的額外套件不在依賴中。

## 架構

所有函式庫程式碼都在 `src/xie/graphics/`。公開 API 從 `xie/graphics/__init__.py` 重新匯出。`tests/` 下的測試檔與 `src/xie/graphics/` 的模組一對一同名。

### 繪圖模型（整體架構）

一個字形是一棵形狀樹，經由渲染管線繪出：

- **Character**（`character.py`）—— 一個具名字形，包住一個 **Component**。
- **Component**（`component.py`）—— 一組 **Stroke**，帶有 `ComponentInfo` 與一個 Pane。
- **Stroke**（`stroke.py`）—— 筆劃類型名稱 + **StrokePath**（幾何）+ **StrokePosition**（位置）。`Stroke.draw()` 會建立 translate/scale 變換，把它的 info pane 映射到 state pane，然後繪出其路徑。
- **StrokePath**（`stroke_path.py`）—— 一串 **Segment**（`segment.py`）：`BeelineSegment`（直線）與 `QCurveSegment`（二次貝茲曲線），座標點皆是*相對於前一個終點*來表示。曲線的邊界框由 `quadratic.py` 的 `solveMin`/`solveMax` 求極值算出。

所有形狀都實作 `Shape.draw(drawingSystem)`；`DrawingSystem.draw(shape)` 只是把呼叫轉派回形狀本身。

### 兩套座標系統與 Pane

- 筆劃/線段的幾何是在固定的 256×256 來源邊界中定義的；`DrawingSystem._convertPointByBoundary` 會縮放到畫布尺寸。
- **Pane**（`shape.py`）是一個矩形，扮演兩種角色：「info pane」（形狀的自然邊界框）與「state pane」（實際擺放的位置）。筆劃與部件的排版/縮放是透過 `transformRelativePointByTargetPane` / `transformRelativePaneByTargetPane` 在兩者之間變換點與 pane 來完成。`DrawingSystem`（`drawing.py`）在繪製過程中維護一個 numpy 3×3 矩陣堆疊（save/restore/translate/scale）以進行這些變換。

### 透過工廠建構（`factory.py`）

- **StrokeSpec** 以三種方式之一描述一個筆劃：以中文類型名稱 + 參數、以明確的 segments、或以 spline 控制點串列（絕對座標，內部會轉為相對座標）。
- **StrokeFactory** 持有 `strokePathMap`，一個把約 40 種中文筆劃類型名稱（點、橫、豎、撇、捺、橫折鉤……）映射到 `stroke_path.py`（最大的模組）中 `StrokePathGenerator_*` 類別的 dict。每個 generator 的 `parseExpression`/`computeStrokeSegments` 會把參數轉成 segments。要新增筆劃類型，就是在該檔案新增 generator 類別並註冊到這個 map。
- **SegmentFactory**（`segment.py`）提供 `generateSegments_<名>` 輔助函式，產生 generator 用來組合的基礎筆劃片段。
- **ComponentFactory** 從筆劃建構 Component，或把既有的 component 重新擺放到新的 pane（複合字就是這樣組裝的）。

### 輸出後端（`canvas.py`）

渲染目標以 `CanvasController` 子類別的形式插入，接收 `moveTo`/`lineTo`/`qCurveTo` 以及繪製前後的 hook：Tk、Wx、SVG（`SvgCanvasController`）、TrueType 字形（`TrueTypeGlyphCanvasController`，不自行 import 字型套件，而是由呼叫端以 `changeGlyph()` 傳入提供 `glyphPen()`/`clear()` 的 glyph 物件），以及文字編碼（`BaseTextCanvasController`、`EncodedTextCanvasController` —— 測試用它來驗證繪製輸出）。GUI/字型相關的 import 都是在建構子內延遲載入，所以只有用到該後端時才需要安裝那些額外套件。

**TextCodec**（`utils.py`）把繪出的字編碼為文字表達式（`0.x.y` 起點 / `1.x.y` 終點 / `2.x.y` 控制點，點之間以 `,` 分隔、筆劃之間以 `/` 分隔）—— 這就是測試用來比對的格式。
