import os, shutil

dist_dir = 'dist'
if os.path.exists(dist_dir):
    shutil.rmtree(dist_dir)
os.makedirs(dist_dir, exist_ok=True)

# Copy static assets
shutil.copytree('static', os.path.join(dist_dir, 'static'))

# Copy HTML
with open('templates/index.html', 'r', encoding='utf-8') as f:
    html = f.read()

with open(os.path.join(dist_dir, 'index.html'), 'w', encoding='utf-8') as f:
    f.write(html)

# Cloudflare Pages Redirects & Headers
with open(os.path.join(dist_dir, '_redirects'), 'w', encoding='utf-8') as f:
    f.write('/* /index.html 200\n')

with open(os.path.join(dist_dir, '_headers'), 'w', encoding='utf-8') as f:
    f.write('/*\n  Access-Control-Allow-Origin: *\n')

print("✓ Cloudflare Pages dist package built successfully in ./dist")
