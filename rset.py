from kit import *
def setup(sc,W,H,SPP):
    sc.render.engine='CYCLES';c=sc.cycles;c.samples=SPP;c.use_adaptive_sampling=True;c.adaptive_threshold=.03;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_prefilter='ACCURATE';c.max_bounces=5;c.diffuse_bounces=2;c.glossy_bounces=2;c.transmission_bounces=2;c.sample_clamp_indirect=4;c.caustics_reflective=c.caustics_refractive=False
    sc.render.use_persistent_data=False;sc.render.resolution_x=W;sc.render.resolution_y=H;sc.render.use_motion_blur=False
    sc.view_settings.view_transform='AgX'
    try: sc.view_settings.look='AgX - Medium High Contrast'
    except Exception as e: print(e)
    sc.view_settings.exposure=.30
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.compression=10
    c.use_light_tree=False;c.max_bounces=4
