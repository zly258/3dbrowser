# Real federated BIM project / 真实多专业 BIM 工程

**West Riverside Hospital (IFC4)**: seven source disciplines, architecture, structure, mechanical, plumbing, electrical, fire alarm and sprinklers. Donated by Wawan Solihin, distributed by the University of Auckland OpenIFC Model Repository, licensed **CC BY 3.0**, as identified by the [IFC-Bench model card](https://huggingface.co/datasets/ifc-bench/ifc-bench/blob/main/projects/west_riverside_hospital/model_card.md). [License](https://creativecommons.org/licenses/by/3.0/). No artificial array or duplicated source files. Only one schema/version per discipline is used; the IFC4 counterparts are not mixed with IFC2X3.

| Metric | Measured |
|---|---:|
| IFC files | 7 |
| IFC source bytes | 223,562,189 |
| Product IDs with geometric placements | 63,182 |
| Original geometry placements | 97,583 |
| Source geometry IDs (per discipline) | 38,819 |
| Triangles across placements | 15,334,832 |
| NBIM v11 output | 42,123,272 bytes |
| Spatial chunks | 1,018 |
| Indexed basic property records | 63,182 |
| Basic property rows | 315,910 |

The converter streams each source IFC with WebIFC 0.0.74, preserves source placement matrices and IDs (discipline + Express ID), shares source geometry per spatial chunk and applies one explicit Y-up to Z-up rotation. It uses the repository's NBIM v11 encoder and embedded NBIP index. The displayed 97.6K statistic counts geometry placements, not 97.6K distinct IFC products. Each product may contain more than one geometry placement. The converted file carries five basic IFC properties per product, not a complete IFC Pset/spatial-tree transcription. Source schema and physical accuracy have not been certified. Raw WebIFC emitted triangulation warnings on some source elements; geometry not returned by the parser is not invented. All 1,018 binary chunks were independently decoded with the repository's NBIM reader: 97,583 placements, 63,182 referenced source product IDs and 15,334,832 triangles matched. A sample embedded property record was read back from NBIP. The Chinese screenshot shows some source-discipline geometry detached from the architectural envelope; source placements were retained as exported and cross-discipline registration has not been verified. This is a geometry streaming/load test, not a coordinated BIM deliverable.

## Actual browser test

- Loading all seven IFC source files directly in one operation caused the cloud Chromium tab to crash at the visible 46% reading stage.
- Loading the derived NBIM v11 file succeeded, with 97.6K placements, 15.33M source triangles and 138.9 MB viewer geometry estimate. Observed 25/1,018 resident chunks at 6.238 seconds, and later 451/1,018 and 504/1,018 resident chunks. A subsequent [Chinese session screenshot](../hospital-detail-zh.png) shows 246/1,018 resident chunks. The [actual screenshot](../hospital-en.png) shows 88/1,018 resident chunks and visible hospital architecture. This is view-dependent streaming, not a full-load time or FPS claim; the 138.9 MB estimate is not total browser process memory.
- Tested Linux x64, Node 24, Chromium 158 software WebGL (SwiftShader), source commit 40998ce111d712e5e92d544a67860673b310c202. Large-scene screenshots can be slow on this software renderer. No hardware GPU speed claim.

中文：七份原始 IFC 同时打开在云端浏览器崩溃，经过实例保留与空间分块编码为 NBIM v11 后成功显示。真实源文件实际解析 63,182 个带几何的产品、97,583 个原始几何放置实例、1,533 万三角面。不是复制阵列，也不把 IFC 的全部 STEP 记录数当作模型构件数。NBIM 文件只索引了源文件、Express ID、GlobalId、IFC 类别、名称五项属性，未声称完整工程属性集或坐标配准验收。已使用项目自身解码器回读全部 1,018 分块，实例数、产品 ID 数、面数均与写入一致；中文实拍中部分专业几何与建筑分离，未擅自移动或对齐原始数据，不作为工程协调模型。首页仅展示建筑专业单独载入后的真实画面，14,409 产品、31,029 原始实例、4,917,251 三角面，截图确认 CH 226/226；裁切主建筑以避免周边无关场景干扰，未修改几何。

## Reproduction / 复现

Download the seven original IFC4 files listed with SHA-256 in [verification.json](verification.json), keeping the original filenames. In the repository root:

```bash
npm ci
node -e "require('esbuild').buildSync({entryPoints:['docs/showcase/hospital/convert-hospital.ts'],bundle:true,format:'esm',platform:'node',target:'node22',external:['web-ifc','brotli-dec-wasm','brotli-dec-wasm/*'],outfile:'node_modules/.cache/hospital-real.mjs'})"
node node_modules/.cache/hospital-real.mjs /path/to/ifc-folder /path/to/hospital.nbim
npm run dev
```

Open the generated `hospital.nbim` in the application. To reproduce the focused architecture-only figure, run the same converter with `arc` as an optional final argument: `node node_modules/.cache/hospital-real.mjs /path/to/ifc-folder /path/to/architecture.nbim arc`. This preserves 14,409 products, 31,029 original placements and 4,917,251 triangles; the actual application screenshot shows CH 226/226. The homepage figure is an unscaled crop of that original screenshot around the principal hospital building, not a modified model. [Full original view](../hospital-architecture-en.png). Other seven-discipline tests remain separate. [Raw browser observations](raw-browser-observations.json) · [NBIM browser observations](nbim-browser-observations.json). Source files are not bundled in the repository; download them under the original license.
