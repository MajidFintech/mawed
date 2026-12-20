from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).parent
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=b.new_page(viewport={'width':1440,'height':1000},accept_downloads=True)
    errors=[]; page.on('pageerror',lambda e:errors.append(str(e)))
    page.evaluate("Object.defineProperty(window,'localStorage',{value:{data:{},getItem(k){return this.data[k]??null},setItem(k,v){this.data[k]=String(v)}}})")
    page.set_content((ROOT/'index.html').read_text())
    assert page.locator('h1').inner_text()=='يومك المالي أوضح.'
    result=page.evaluate('''()=>{let m=MawedTest,s=m.demo(),t=new Date(),d=m.forecast(s),f=m.forecast(s,7),g=m.forecast(s,14);return {base:d.end,minimum:f.min,stress:g.min,baseMin:d.min,balance:m.balance(s),priority:m.queue(s)[0].r.id,exact:m.cents('1.23')}}''')
    assert result=={'base':1410000,'minimum':-600000,'stress':-1150000,'baseMin':1250000,'balance':1250000,'priority':'i1','exact':123},result
    print('Financial engine:',result)
    page.screenshot(path=str(ROOT.parent/'mawed-desktop.png'),full_page=True)
    for width in [320,390,768,1440]:
        page.set_viewport_size({'width':width,'height':844})
        for tab in ['home','invoices','cash']:
            page.locator(f'[data-act=go][data-view={tab}]:visible').first.click()
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),(width,tab)
        print('Responsive:',width,'PASS')
    page.set_viewport_size({'width':390,'height':844});page.locator('#mobile [data-view=home]').click();page.screenshot(path=str(ROOT.parent/'mawed-mobile.png'),full_page=True)
    page.locator('#mobile [data-view=invoices]').click()
    page.locator('[data-act=pay][data-id=i1]').click();page.locator('input[name=amount]').fill('8500');page.locator('form button[type=submit]').click();assert 'لا يتجاوز' in page.locator('.error').inner_text()
    page.locator('input[name=amount]').fill('1000.25');page.locator('form button[type=submit]').click();assert page.evaluate('MawedTest.balance(MawedTest.getState())')==1350025
    saved=page.evaluate('localStorage.getItem(\"mawed.v1\")');page.close();page=b.new_page(viewport={'width':390,'height':844},accept_downloads=True);page.on('pageerror',lambda e:errors.append(str(e)));page.evaluate("s=>Object.defineProperty(window,'localStorage',{value:{data:{'mawed.v1':s},getItem(k){return this.data[k]??null},setItem(k,v){this.data[k]=String(v)}}})",saved);page.set_content((ROOT/'index.html').read_text());assert page.evaluate('MawedTest.balance(MawedTest.getState())')==1350025
    page.locator('#mobile [data-view=invoices]').click();page.locator('[data-act=details][data-id=i1]').click();page.locator('[data-act=undo]').click();page.locator('[data-act=confirm]').click();assert page.evaluate('MawedTest.balance(MawedTest.getState())')==1250000
    page.locator('[data-act=add]:visible').first.click();page.locator('[name=name]').fill('<script>test</script>');page.locator('[name=number]').fill('INV-1042');page.locator('[name=amount]').fill('999.99');page.locator('form button[type=submit]').click();assert 'مكرر' in page.locator('.error').inner_text();page.locator('[name=number]').fill('NEW-1');page.locator('form button[type=submit]').click();assert page.locator('h3').filter(has_text='<script>test</script>').count()==1
    page.locator('#search').fill('NEW-1');assert page.locator('.record').count()==1
    page.locator('[data-act=follow]').click();assert '999.99' in page.locator('#message').input_value();page.locator('[data-act=log-follow]').click()
    page.locator('#mobile [data-view=cash]').click();page.locator('[data-act=pay][data-id=e1]').click();page.locator('[name=amount]').fill('100');page.locator('form button[type=submit]').click();assert page.evaluate('MawedTest.balance(MawedTest.getState())')==1240000
    page.locator('footer [data-act=settings]').click()
    with page.expect_download() as dl: page.locator('[data-act=export]').click()
    backup=dl.value.path();assert backup.exists();page.locator('[data-act=reset-empty]').click();page.locator('[data-act=confirm]').click();assert page.evaluate('MawedTest.getState().records.length')==0
    page.locator('#restore').set_input_files(backup);page.locator('[data-act=confirm]').click();assert page.evaluate('MawedTest.getState().records.length')==8
    assert not errors,errors
    print('UI: overpayment rejection, partial payment, persistence, reversal, duplicate rejection, escaping, search, follow-up, expense, export/reset/restore PASS')
    b.close()
