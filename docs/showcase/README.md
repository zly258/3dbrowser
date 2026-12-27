# Real assembly viewing and clipping test / 真实装配体查看与剖切实测

Tests use the repository source at `0d78c129e30a450eb6c9c73029791bb8773de5d9`, plus the small clipping-plane reference synchronization fix included with this showcase. Linux x64, Node.js 24, Chromium 158 headless, SwiftShader software WebGL, 1600×900, DPR 1. No customer data was used.

## Public test model / 公开测试模型

The 111-solid pipe-rack model is an actual reconstructed STEP file from the public [Mesh2STEP engineering showcase](https://github.com/zly258/mesh2step/tree/main/docs/showcase/complex). Download `piping-rack-sample.zip` there and extract `flanged_process_piping_rack/reconstructed.step`. It is an explicitly synthetic engineering test, not an installed plant or manufacturing model.

- Actual STEP file: 521,779 bytes. Viewer reported 111 components, 9.5K triangles, one loaded chunk.
- Clicked the actual pipe instance: name `圆管_D48_L280`; geometry 6; displayed dimensions 280.00 × 47.65 × 48.00, 212 vertices / 208 triangles. These are mesh estimates, not exact B-Rep engineering dimensions.
- The X-axis section slider exposed the pipe cross-sections after correcting the renderer's stale clipping-plane array reference. At 58% range, automated screenshot comparison found 68,974 changed pixels above RGB difference 15 within a 487,090-pixel model region. TypeScript typecheck passed.

[English selection screenshot](selection-en.png) · [中文选取截图](selection-zh.png) · [English clipping screenshot](clipping-en.png) · [中文剖切截图](clipping-zh.png) · [verification JSON](verification.json).

The renderer's estimated displayed memory (0.3 MB) is not total process memory. The selected part's mass properties are approximate triangulated results.

## Larger synthetic fixture / 大规模合成测试

[Download the 3×3 and 10×10 rack-array GLB ZIP](rack-array-coarse.zip). The 10×10 specimen (100 repeated racks, 11,100 component nodes, 1,461,200 triangles; uncompressed GLB 1,990,504 bytes) is an explicit repeated assembly of the same public STEP components, tessellated coarsely for demonstration, not a real plant model.

On the test machine the browser reported **11.1K components, 1.46M source triangles, 50.5 MB viewer estimate and 4/8 chunks** after 9.026 seconds from file input to the observed status. The viewer uses bounded on-demand chunk residency; this is an intermediate-residency observation, not a full-render performance certificate. The [subsequent actual screenshot](array-11100-en.png) shows all 8/8 chunks loaded; no precise full-load timing was measured. The GLB input is Y-up and is displayed at a different orientation from the source STEP in the viewer, which is acceptable for the stress fixture but not evidence of orientation parity. The original high-detail 14.13M-triangle fixture also reached 4/8 chunks but a whole-page screenshot timed out under software rendering. No hardware FPS or full-load time is claimed. 中文：11,100 零件合成阵列在 9.026 秒时显示 4/8 分块，随后实际截图确认 8/8 分块加载；未测出精确完整加载耗时。标准 Y-up GLB 与 STEP 在查看器中显示取向不同，这个压力样例不作为工程坐标一致性验证。

The upright 3×3 fixture contains 999 components and 131,508 triangles. The viewer displayed 999 / 131.5K / 4.5 MB estimated / CH 1/1. A root orientation rotation explicitly adapts the synthetic fixture to the current viewer coordinate convention. See [English 999-instance screenshot](array-999-en.png), [中文 999 实例截图](array-999-zh.png), and [actual status](array-999-results.json).

[11,100 array observation JSON](array-results.json) · [Generator](make-rack-array.py)

Generate with CadQuery in Python:

```bash
python docs/showcase/make-rack-array.py reconstructed.step rack-array.glb 10
python docs/showcase/make-rack-array.py reconstructed.step rack-array-3x3-upright.glb 3 --viewer-z-up
```

For the selection and clipping integration check, run the viewer with `npm ci && npm run dev`; install Playwright and Pillow in a Python environment, then:

```bash
python docs/showcase/verify-clipping.py reconstructed.step
```

The clip check uses the actual click, switch, and slider at the default fit view; it verifies visible viewport differences rather than slider values alone. Screenshot language follows the actual application UI, with source property names left unchanged.
