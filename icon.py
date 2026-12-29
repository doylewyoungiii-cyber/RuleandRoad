from playwright.sync_api import sync_playwright
S='''<body style="margin:0"><svg width="512" height="512" viewBox="0 0 512 512"><rect width="512" height="512" fill="#14213a"/><circle cx="350" cy="168" r="44" fill="#f2b85c"/><path d="M0 268h512v244H0z" fill="#9c4a31"/><path d="M96 268h320" stroke="#f3dcb2" stroke-width="16"/><path d="M256 276c40 22-70 36-20 66s110 40 40 72-150 40-120 98h210c-40-60 40-76 60-128s-90-56-100-76 10-24-30-32z" fill="#f3dcb2"/></svg>'''
with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_page(viewport={'width':512,'height':512});g.set_content(S);g.screenshot(path='out/icon.png');b.close()
