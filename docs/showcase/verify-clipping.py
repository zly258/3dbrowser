"""Visual integration check. Start npm run dev and extract the public rack STEP first.
Requires playwright and Pillow. Uses actual UI controls; does not inject model state.
"""
import argparse, re
from pathlib import Path
from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

parser=argparse.ArgumentParser()
parser.add_argument('step',type=Path)
parser.add_argument('--url',default='http://127.0.0.1:5173/')
parser.add_argument('--browser',default=None)
parser.add_argument('--out',type=Path,default=Path('clip-verification'))
args=parser.parse_args()
args.out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
    launch={'headless':True,'args':['--enable-webgl','--use-angle=swiftshader','--enable-unsafe-swiftshader']}
    if args.browser:launch['executable_path']=args.browser
    browser=p.chromium.launch(**launch)
    page=browser.new_page(viewport={'width':1600,'height':900},device_scale_factor=1,locale='en-US')
    page.goto(args.url,wait_until='domcontentloaded')
    page.wait_for_selector('input[type=file]',state='attached')
    page.locator('input[type=file]').first.set_input_files(str(args.step.resolve()))
    page.wait_for_function("()=>document.body.innerText.includes('111')&&document.body.innerText.includes('CH 1/1')",timeout=90000)
    page.wait_for_timeout(500)
    page.mouse.click(721,183)
    page.wait_for_timeout(400)
    assert '圆管_D48_L280' in page.locator('body').inner_text(),'Expected instance selection'
    before=args.out/'before.png';after=args.out/'after.png'
    page.screenshot(path=str(before))
    page.get_by_role('button',name='Tools',exact=True).click()
    page.get_by_text('Clip',exact=True).click()
    panel=page.locator('.ui-clip-panel-body')
    panel.get_by_role('switch').first.click()
    row=panel.locator('.ui-clip-axis-row').nth(0)
    if not row.locator('input[type=checkbox]').is_checked():
        row.locator('label.ui-checkbox').click()
    bb=row.locator('.ui-dual-slider').bounding_box()
    page.mouse.click(bb['x']+bb['width']*.58,bb['y']+bb['height']/2)
    page.wait_for_timeout(1200)
    page.screenshot(path=str(after))
    box=(448,80,1175,750)
    delta=ImageChops.difference(Image.open(before).convert('RGB').crop(box),Image.open(after).convert('RGB').crop(box))
    changed=sum(max(pixel)>15 for pixel in delta.getdata())
    assert changed>10000,f'Expected visible clipping, only {changed} pixels changed'
    print(f'PASS: picked pipe, clipping changed {changed} viewport pixels.')
    browser.close()
