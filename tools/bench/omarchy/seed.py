import sys,time,shutil,os; sys.path.insert(0,os.path.dirname(__file__)); import bench as B
for app in ['blodo','flea','folio','strata','maia','openx']:
    p=B.launch(app,B.DIRS['normal'])
    try: time.sleep(4)
    finally: B.stop(p)
    h=B.W+'/run/h/.cache'
    for d in ['mesa_shader_cache','radv_builtin_shaders','fontconfig','rune/pipeline-cache','nvidia','qtshadercache-x86_64-little_endian-lp64','gtk-4.0','gpui-wgpu']:
        if os.path.isdir(f'{h}/{d}'): shutil.copytree(f'{h}/{d}',f'{B.W}/seed/{app}/.cache/{d}',dirs_exist_ok=True)
    print(app,os.listdir(h))
