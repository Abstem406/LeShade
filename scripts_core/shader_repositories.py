"""Registry of shader repositories bundled with LeShade."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ShaderRepository:
    key: str
    url: str
    branch: str
    description: str
    effects: tuple[str, ...] = ()
    requires: tuple[str, ...] = ()
    all_effects: bool = False


REPOSITORIES: tuple[ShaderRepository, ...] = (
    ShaderRepository(
        key='Crosire slim',
        url='https://github.com/crosire/reshade-shaders',
        branch='slim',
        description='Official built-ins: Deband, DisplayDepth, UIMask.',
        effects=(
            'Daltonize.fx', 'Deband.fx', 'DisplayDepth.fx', 'LUT.fx', 'UIMask.fx', 
        ),
    ),
    ShaderRepository(
        key='Crosire legacy',
        url='https://github.com/crosire/reshade-shaders',
        branch='legacy',
        description='Legacy effects: AdaptiveSharpen, AmbientLight, MagicBloom, DOF, Bloom.',
        effects=(
            'AdaptiveSharpen.fx', 'AmbientLight.fx', 'Bloom.fx', 'Colourfulness.fx', 'DOF.fx', 
            'Denoise.fx', 'FakeMotionBlur.fx', 'FilmGrain2.fx', 'FilmicPass.fx', 
            'FineSharp.fx', 'GaussianBlur.fx', 'Glitch.fx', 'HQ4X.fx', 'HSLShift.fx', 
            'HighPassSharpen.fx', 'LevelsPlus.fx', 'LightDoF.fx', 'MagicBloom.fx', 
            'NightVision.fx', 'ReflectiveBumpMapping.fx', 
        ),
    ),
    ShaderRepository(
        key='Sweet FX',
        url='https://github.com/CeeJayDK/SweetFX',
        branch='master',
        description='SMAA, CAS, LumaSharpen, Technicolor, FilmGrain.',
        effects=(
            'ASCII.fx', 'Border.fx', 'CAS.fx', 'CRT.fx', 'Cartoon.fx', 
            'ChromaticAberration.fx', 'ColorMatrix.fx', 'Compare.fx', 'Curves.fx', 'DPX.fx', 
            'FXAA.fx', 'FakeHDR.fx', 'FilmGrain.fx', 'Layer.fx', 'Levels.fx', 
            'LiftGammaGain.fx', 'LumaSharpen.fx', 'Monochrome.fx', 'Nostalgia.fx', 'SMAA.fx', 
            'Sepia.fx', 'Splitscreen.fx', 'Technicolor.fx', 'Technicolor2.fx', 'Template.fx', 
            'Tonemap.fx', 'Vibrance.fx', 'Vignette.fx', 
        ),
    ),
    ShaderRepository(
        key='Prod80',
        url='https://github.com/prod80/prod80-ReShade-Repository',
        branch='master',
        description='Full colour-grading suite, LUTs, Bloom, Sharpening.',
        effects=(
            'PD80_01A_RT_Correct_Contrast.fx', 'PD80_01B_RT_Correct_Color.fx', 
            'PD80_01_Color_Gamut.fx', 'PD80_02_Bloom.fx', 'PD80_02_Bonus_LUT_pack.fx', 
            'PD80_02_Cinetools_LUT.fx', 'PD80_02_LUT_Creator.fx', 
            'PD80_03_Color_Space_Curves.fx', 'PD80_03_Curved_Levels.fx', 
            'PD80_03_Filmic_Adaptation.fx', 'PD80_03_Levels.fx', 
            'PD80_03_Shadows_Midtones_Highlights.fx', 'PD80_04_BlacknWhite.fx', 
            'PD80_04_Color_Balance.fx', 'PD80_04_Color_Gradients.fx', 
            'PD80_04_Color_Isolation.fx', 'PD80_04_Color_Temperature.fx', 
            'PD80_04_Contrast_Brightness_Saturation.fx', 'PD80_04_Magical_Rectangle.fx', 
            'PD80_04_Saturation_Limit.fx', 'PD80_04_Selective_Color.fx', 
            'PD80_04_Selective_Color_v2.fx', 'PD80_04_Technicolor.fx', 'PD80_05_Sharpening.fx', 
            'PD80_06_Chromatic_Aberration.fx', 'PD80_06_Depth_Slicer.fx', 
            'PD80_06_Film_Grain.fx', 'PD80_06_Luma_Fade.fx', 'PD80_06_Posterize_Pixelate.fx', 
        ),
    ),
    ShaderRepository(
        key='qUINT',
        url='https://github.com/martymcmodding/qUINT',
        branch='master',
        description='Lightroom grading, SSR, MXAO, Bloom, Deband.',
        effects=(
            'qUINT_bloom.fx', 'qUINT_deband.fx', 'qUINT_dof.fx', 'qUINT_lightroom.fx', 
            'qUINT_mxao.fx', 'qUINT_sharp.fx', 'qUINT_ssr.fx', 
        ),
    ),
    ShaderRepository(
        key='iMMERSE',
        url='https://github.com/martymcmodding/iMMERSE',
        branch='main',
        description='SMAA, MXAO ambient occlusion, depth-aware Sharpen.',
        effects=(
            'MartysMods_FILMGRAIN.fx', 'MartysMods_LAUNCHPAD.fx', 'MartysMods_MXAO.fx', 
            'MartysMods_SHARPEN.fx', 'MartysMods_SMAA.fx', 'MartysMods_SOLARIS.fx', 
        ),
    ),
    ShaderRepository(
        key='MLUT',
        url='https://github.com/TheGordinho/MLUT',
        branch='master',
        description='Large collection of LUT-based colour grades (over 2 GB).',
        all_effects=True,
    ),
    ShaderRepository(
        key='Insane shaders',
        url='https://github.com/LordOfLunacy/Insane-Shaders',
        branch='master',
        description='Oilify, ReVeil, ContrastStretch, BilateralComic.',
        effects=(
            'Bessel_Bloom.fx', 'BilateralCS.fx', 'BilateralComic.fx', 'CMAA_2.fx', 
            'ContrastStretch.fx', 'DeepFry.fx', 'Dehaze.fx', 'GaussianBlurCS.fx', 
            'Halftone.fx', 'LocalContrastCS.fx', 'Mouse.fx', 'Oilify.fx', 'ReVeil.fx', 
            'SharpContrast.fx', 'UIMaskCreator.fx', 'VRS_Map.fx', 
        ),
    ),
    ShaderRepository(
        key='RS Retro Arch',
        url='https://github.com/Matsilagi/RSRetroArch',
        branch='main',
        description='Curated RetroArch CRT and retro effects.',
        effects=(
            '3DFX.fx', 'ArtifactColors.fx', 'BasicCRT.fx', 'CRT-Frutbunn.fx', 
            'CRT-NewPixie.fx', 'CRT-Yee64.fx', 'CRT-Yeetron.fx', 'CRTAperture.fx', 'CRTCX.fx', 
            'CRTCaligari.fx', 'CRTEasymode.fx', 'CRTFakeLottes.fx', 'CRTGeom.fx', 
            'CRTHyllian.fx', 'CRTKurg.fx', 'CRTLottes.fx', 'CRTLottes2.fx', 'CRTPi.fx', 
            'CRTPotatoCool.fx', 'CRTPotatoWarm.fx', 'CRTRefresh.fx', 'CRTSim.fx', 'CRTcgwg.fx', 
            'Cathode.fx', 'Chromaticity.fx', 'ChromaticitySimplified.fx', 'ColorMAME.fx', 
            'CoolRetroTerminal.fx', 'DOSGame.fx', 'Deconverge.fx', 'Defocus.fx', 
            'EGAfilter.fx', 'GTU.fx', 'ImageAdjustment.fx', 'JPEG.fx', 'LeiFX_OA.fx', 
            'MAMEPostProc.fx', 'MCAmber.fx', 'MCGreen.fx', 'MCOrange.fx', 'MMJCelShader.fx', 
            'MattiasCRT.fx', 'MetaCRT.fx', 'N64_3Point.fx', 'NTSCCustom.fx', 
            'NTSC_RetroArch.fx', 'NTSC_RetroArch_NoScanlines.fx', 'NTSC_XOT.fx', 'PAL.fx', 
            'Phosphor.fx', 'PowerVR2.fx', 'R57_PAL.fx', 'R57_PAL_NEW.fx', 'RGBLCD.fx', 
            'RetroCRT.fx', 'TVCRTPixels.fx', 'Technicolor.fx', 'VHS.fx', 'VHS_RA.fx', 
            'cmyk_halftone_dot.fx', 'crt-nes-mini.fx', 'lcd-grid.fx', 'mdapt.fx', 
            'nGlide_3DFX.fx', 'ntsc.fx', 'scanlines-abs.fx', 'scanlines-fract.fx', 
            'sgenpt-mix.fx', 'vt220.fx', 'vt220_frame.fx', 'vt220_night.fx', 'zfast_crt.fx', 
        ),
    ),
    ShaderRepository(
        key='CRT Royale',
        url='https://github.com/akgunter/crt-royale-reshade',
        branch='master',
        description='CRT-Royale monitor emulation port from Libretro.',
        effects=(
            'crt-royale.fx', 
        ),
    ),
    ShaderRepository(
        key='Glamarye Fast Effects',
        url='https://github.com/rj200/Glamarye_Fast_Effects_for_ReShade',
        branch='main',
        description='Fast FXAA, AO, sharpening, DOF and fake GI in one shader.',
        effects=(
            'Detect_menus_and_videos_wrapper.fx', 'Glamayre_Fast_Effects.fx', 'fastBlur.fx', 
            'rj_sharpen.fx', 'warpsharp.fx', 
        ),
    ),
    ShaderRepository(
        key='ReShade HDR Shaders',
        url='https://github.com/EndlesslyFlowering/ReShade_HDR_shaders',
        branch='master',
        description='HDR analysis, inverse tone mapping, SDR to HDR.',
        effects=(
            'lilium__blue_noise_dithering.fx', 'lilium__cas_hdr.fx', 'lilium__filmgrain.fx', 
            'lilium__hdr_and_sdr_analysis.fx', 'lilium__hdr_black_floor_fix.fx', 
            'lilium__hdr_brightness_adjustment.fx', 'lilium__inverse_tone_mapping.fx', 
            'lilium__map_sdr_into_hdr.fx', 'lilium__rcas_hdr.fx', 'lilium__sdr_trc_fix.fx', 
            'lilium__test_pattern_generator.fx', 'lilium__tone_mapping.fx', 
        ),
    ),
    ShaderRepository(
        key='Pumbo Auto HDR',
        url='https://github.com/Filoppi/PumboAutoHDR',
        branch='master',
        description='AutoHDR and HDR tonemapping helpers.',
        effects=(
            'AdvancedAutoHDR.fx', 'ConvertColorSpace.fx', 
        ),
    ),
    ShaderRepository(
        key='PotatoFX',
        url='https://github.com/GimleLarpes/potatoFX',
        branch='main',
        description='HDR-compatible color and noise shaders.',
        effects=(
            'pCamera.fx', 'pColorNoise.fx', 'pColors.fx', 'pPalettePosterize.fx', 
        ),
    ),
    ShaderRepository(
        key='ReShade Simple HDR Shaders',
        url='https://github.com/MaxG2D/ReshadeSimpleHDRShaders',
        branch='main',
        description='HDR Bloom, MotionBlur, Saturation.',
        effects=(
            'HDRBloom.fx', 'HDRMotionBlur.fx', 'HDRSaturation.fx', 
        ),
    ),
    ShaderRepository(
        key='AstrayFX',
        url='https://github.com/BlueSkyDefender/AstrayFX',
        branch='master',
        description='DLAA+, RadiantGI, Clarity, Smart_Sharp.',
        effects=(
            'BloomingHDR.fx', 'Clarity.fx', 'DLAA_Plus.fx', 'Depth_Cues.fx', 'Flair.fx', 
            'GloomAO.fx', 'Limbo_Mod.fx', 'NFAA.fx', 'RadiantGI.fx', 'Smart_Sharp.fx', 
            'SnowScape.fx', 'Temporal_AA.fx', 'Trails.fx', 
        ),
    ),
    ShaderRepository(
        key='FXShaders',
        url='https://github.com/luluco250/FXShaders',
        branch='master',
        description='NeoBloom, HexLensFlare, NormalMap, ArcaneBloom.',
        effects=(
            'AdaptiveTonemapper.fx', 'ArcaneBloom.fx', 'ArtisticVignette.fx', 
            'AspectRatioSuite.fx', 'CRT_Lottes.fx', 'CRT_Yee64.fx', 'CRT_Yeetron.fx', 
            'Checkerboard.fx', 'ColorLab.fx', 'Cursor.fx', 'DepthAlpha.fx', 'Dither.fx', 
            'Flashlight.fx', 'FlexibleCA.fx', 'FocalDOF.fx', 'FramerateLimiter.fx', 
            'GrainSpread.fx', 'HexLensFlare.fx', 'LiquidLens.fx', 'MBMB.fx', 'MagicHDR.fx', 
            'MinimalColorGrading.fx', 'MultiFX.fx', 'NeoBloom.fx', 'NormalMap.fx', 
            'Overlay.fx', 'PiecewiseFilmicTonemap.fx', 'Pong.fx', 'RetroFog.fx', 'SCurve.fx', 
            'Sketch.fx', 'TrackingRays.fx', 'UnrealLens.fx', 'Unsharp.fx', 
            'VirtualResolution.fx', 'WhitepointFixer.fx', 
        ),
    ),
    ShaderRepository(
        key='Anagrama Collection',
        url='https://github.com/nullfrctl/reshade-shaders',
        branch='main',
        description='Cinematic anamorphic and blur effects',
        effects=(
            'anamorpho.fx', 'blur.fx', 'hyperblur.fx', 
        ),
    ),
    ShaderRepository(
        key='Ann-ReShade',
        url='https://github.com/AnastasiaGals/Ann-ReShade',
        branch='main',
        description='Artistic effects, requires CShade',
        effects=(
            'BAYER.fx', 'CMYK.fx', 'DINN - BASE.fx', 'DINN - DIFF.fx', 'DINN - GAUSS.fx', 
            'PixelShifter.fx', 
        ),
        requires=('CShade',),
    ),
    ShaderRepository(
        key='BFBFX',
        url='https://github.com/yplebedev/BFBFX',
        branch='main',
        description='RTGI and SSAO, requires ZenteonFX',
        effects=(
            'AO.fx', 'GI.fx', 'ZenWork.fx', 
        ),
        requires=('ZenteonFX',),
    ),
    ShaderRepository(
        key='BX-Shade',
        url='https://github.com/liuxd17thu/BX-Shade',
        branch='main',
        description='Curve tools, 1D and 3D LUTs',
        effects=(
            'BX_CurveTool.fx', 'BX_GradientMapII.fx', 'BX_XChannelCurve.fx', 
            'BX_XIV_ChromakeyPlus.fx', 'CubeLUT1D.fx', 'CubeLUT3D.fx', 
        ),
    ),
    ShaderRepository(
        key='CobraFX',
        url='https://github.com/LordKobra/CobraFX',
        branch='master',
        description='Gravity, ColorSort, RealLongExposure',
        effects=(
            'CobraMask.fx', 'ColorSort_CS.fx', 'Droste.fx', 'Frequency_CS.fx', 'Gravity.fx', 
            'Gravity_CS.fx', 'Greyscale.fx', 'RealLongExposure.fx', 
        ),
    ),
    ShaderRepository(
        key='CorgiFX',
        url='https://github.com/originalnicodr/CorgiFX',
        branch='master',
        description='FreezeShot, MagnifyingGlass, AspectRatioMultiGrid',
        effects=(
            'AspectRatioMultiGrid.fx', 'CanvasFog.fx', 'CanvasMask.fx', 'ColorMask.fx', 
            'Flip.fx', 'FreezeShot.fx', 'MagnifyingGlass.fx', 'StageDepthPlus.fx', 
            'StageDepthPlus_WithDepthBufferMod.fx', 
        ),
    ),
    ShaderRepository(
        key='Crop and Resize',
        url='https://github.com/P0NYSLAYSTATION/Scaling-Shaders',
        branch='main',
        description='Downsample, crop and resize',
        effects=(
            'PS1Dither.fx', 'Resizer.fx', 
        ),
    ),
    ShaderRepository(
        key='CRT-Dusha',
        url='https://github.com/Riskdiver/CRT-Dusha',
        branch='main',
        description='Motion-clarity CRT simulation',
        effects=(
            'CRT_Dusha.fx', 
        ),
    ),
    ShaderRepository(
        key='CRT-Standalone',
        url='https://github.com/artzox/CRT-Standalone',
        branch='main',
        description='Full CRT signal chain with phosphors and black frame insertion',
        effects=(
            'CRT-Standalone.fx', 
        ),
    ),
    ShaderRepository(
        key='CShade',
        url='https://github.com/papadanku/CShade',
        branch='main',
        description='DLAA, FXAA, optical flow, motion stabilization',
        effects=(
            'cAutoExposure.fx', 'cBloom.fx', 'cBlurH.fx', 'cBlurV.fx', 'cCAS.fx', 
            'cCheckerBoard.fx', 'cDLAA.fx', 'cDots.fx', 'cEnsor.fx', 'cFXAA.fx', 'cFlow.fx', 
            'cGhost.fx', 'cLayer.fx', 'cLens.fx', 'cLetterBox.fx', 'cLipse.fx', 
            'cMotionBlur.fx', 'cMotionStabilization.fx', 'cNoiseBlur.fx', 'cNormalize.fx', 
            'cQuantize.fx', 'cRCAS.fx', 'cShares.fx', 'cSolidColor.fx', 'cSpace.fx', 
            'cThreshold.fx', 'cTransform.fx', 'kContour.fx', 'kDatamosh.fx', 'kMirror.fx', 
        ),
    ),
    ShaderRepository(
        key='Daodan Shaders',
        url='https://github.com/Daodan317081/reshade-shaders',
        branch='master',
        description='ColorIsolation, Comic outlines, AspectRatioComposition',
        effects=(
            'AdaptiveTint.fx', 'AspectRatioComposition.fx', 'ColorIsolation.fx', 
            'ColorIsolation2.fx', 'ColorfulPoster.fx', 'Comic.fx', 'Composition.fx', 
            'DrawOverlay.fx', 'HotsamplingHelper.fx', 'MeshEdges.fx', 'MultiTonePoster.fx', 
            'RemoveTint.fx', 'RetroTint.fx', 'Stats.fx', 'Template.fx', 
        ),
    ),
    ShaderRepository(
        key='Depth3D',
        url='https://github.com/BlueSkyDefender/Depth3D',
        branch='master',
        description='SuperDepth3D stereoscopic 3D and VR depth',
        effects=(
            '3DToElse.fx', 'Anaglyph_to_SBS_or_TAB.fx', 'Depth_Tool.fx', 'Dimension_Plus.fx', 
            'Polynomial_Barrel_Distortion_for_HMDs.fx', 'SuperDepth3D.fx', 
            'SuperDepth3D_WoWvx.fx', 'VirtualNose.fx', 
        ),
    ),
    ShaderRepository(
        key='DeTintX',
        url='https://github.com/chuusou/DeTintX',
        branch='main',
        description='Removes colour tint while preserving brightness"}',
        effects=(
            'DeTintX.fx', 
        ),
    ),
    ShaderRepository(
        key='DH ReShade Shaders',
        url='https://github.com/AlucardDH/dh-reshade-shaders',
        branch='master',
        description='DH_UBER_RT (GI + AO + SSR combined), dh_anime',
        effects=(
            'DH_UI_TextDetect.fx', 'dh_Lain.fx', 'dh_ahoh.fx', 'dh_ambient_remove.fx', 
            'dh_anime.fx', 'dh_canvas.fx', 'dh_pastel_bug.fx', 'dh_sync.fx', 'dh_uber_mask.fx', 
            'dh_uber_motion.fx', 'dh_uber_rt.fx', 'dh_undither.fx', 
            'dh_uniformity_correction.fx', 
        ),
    ),
    ShaderRepository(
        key='fakebilinear2',
        url='https://github.com/WhiteMagicRaven/fakebilinear2',
        branch='main',
        description='Fake bilinear filtering for upscaled pixel art',
        effects=(
            'FakeBilinearFiltering.fx', 'temp5.fx', 'temp6.fx', 'temp7.fx', 'temp8.fx', 
        ),
    ),
    ShaderRepository(
        key='Fast Adaptive AA',
        url='https://github.com/grebord/Fast-Adaptive-AA',
        branch='main',
        description='FXAA v3 variant with a different edge detector',
        effects=(
            'FAAA.fx', 
        ),
    ),
    ShaderRepository(
        key='FGFX',
        url='https://github.com/AlexTuduran/FGFX',
        branch='main',
        description='Large-scale perceptual obscurance and irradiance',
        effects=(
            'FGFXEnergyConservativeFilmGrain.fx', 'FGFXFastCascadedSeparableBlur16X.fx', 
            'FGFXLargeScalePerceptualObscuranceIrradiance.fx', 
        ),
    ),
    ShaderRepository(
        key='Filmic Tonemapping',
        url='https://github.com/Zackin5/Filmic-Tonemapping-ReShade',
        branch='master',
        description='Gamma-correct filmic tonemapping operators',
        effects=(
            'ACESBakingLab.fx', 'ACESNarkowicz.fx', 'HaarmPieterDuikerSimple.fx', 
            'Hejl2015.fx', 'HejlALU.fx', 'Reinhard.fx', 'Uncharted2.fx', 
        ),
    ),
    ShaderRepository(
        key='Fubax Shaders',
        url='https://github.com/Fubaxiusz/fubax-shaders',
        branch='master',
        description='FilmicSharpen, Prism, Aspect Ratio, SimpleGrain',
        effects=(
            'AspectRatio.fx', 'BeforeAfter.fx', 'Chromakey.fx', 'ContrastSharpening.fx', 
            'CurvedMonitor.fx', 'FilmicAnamorphSharpen.fx', 'FilmicSharpen.fx', 'Flipbook.fx', 
            'Image.fx', 'Interlaced.fx', 'LUTTools.fx', 'LensDistort.fx', 'Letterbox.fx', 
            'MonitorGamma.fx', 'PerfectPerspective_Cinema.fx', 'PerfectPerspective_Dual.fx', 
            'PerfectPerspective_Fisheye.fx', 'Prism.fx', 'SimpleGrain.fx', 'SunsetFilter.fx', 
            'TiltShift.fx', 'TripleMonitor.fx', 'Vectorscope.fx', 'Waveform.fx', 
            'ZebraLines.fx', 
        ),
    ),
    ShaderRepository(
        key='GShade-Shaders',
        url='https://github.com/Mortalitas/GShade-Shaders',
        branch='master',
        description='Legacy GShade collection',
        effects=(
            '4xBRZ.fx', 'AdaptiveColorGrading.fx', 'Bumpmapping.fx', 'CA.fx', 'CEOG.fx', 
            'CRTGeomMOD.fx', 'CathodeRayTube.fx', 'Censor.fx', 'ChromaSubSampling.fx', 
            'Clarity2.fx', 'ColShift.fx', 'ColorInversion.fx', 'ColorMod.fx', 
            'ColorToAlpha.fx', 'Composition.fx', 'CrossProcess.fx', 'Deblur.fx', 
            'DepthSharpen.fx', 'DepthSharpenStaticDof.fx', 'DisplayMod.fx', 'DropShadow.fx', 
            'Emboss.fx', 'ExtendedLevels.fx', 'FastSharpen.fx', 'Fisheye Horizontal.fx', 
            'Fisheye Vertical.fx', 'GAUSSIAN.fx', 'GaussianBloom.fx', 'GlobalAlpha.fx', 
            'GuestCRT.fx', 'Halation.fx', 'HueFX.fx', 'ImageSharpening.fx', 'Interlacing.fx', 
            'KeepUI.fx', 'LevelIO.fx', 'LightPersistance.fx', 'LocalContrast.fx', 
            'LumaLines.fx', 'MaskGlowAdvanced.fx', 'MotionFocus.fx', 'OrtonBloom.fx', 
            'PPFX_Bloom.fx', 'PPFX_Godrays.fx', 'PPFX_SSDO.fx', 'PatternShading.fx', 
            'Pirate_Bloom.fx', 'Pirate_Depth_DOF.fx', 'Pirate_Depth_GI.fx', 'Pirate_FXAA.fx', 
            'Reinhard.fx', 'RetroTV.fx', 'SimpleBloom.fx', 'SkySave.fx', 'SmartDeNoise.fx', 
            'SmartNoise.fx', 'Spotlight.fx', 'StageDepth.fx', 'SurfaceBlur.fx', 
            'ThreeColorGradient.fx', 'VHSPro.fx', 'VerticalPreviewer.fx', 'WatchDogs.fx', 
            'WinUaeMaskGlow.fx', 
        ),
    ),
    ShaderRepository(
        key='guestrr Shaders',
        url='https://github.com/guestrr/ReshadeShaders',
        branch='master',
        description='CRT and scanline effects',
        effects=(
            '2D-Scaler-level2.fx', '2D-Scaler.fx', 'Bumpmapping.fx', 'Deblur.fx', 
            'FastSharpen.fx', 'MaskGlowAdvanced.fx', 
        ),
    ),
    ShaderRepository(
        key='KaiserThompson Shaders',
        url='https://github.com/KaiserThompson/Reshade-Shaders',
        branch='main',
        description='UI detection and overall effect, requires ReShade Shaders',
        effects=(
            'Reshade overall effect.fx', 'UIDetectMulti.fx', 
        ),
        requires=('Crosire slim',),
    ),
    ShaderRepository(
        key='lordbean Shaders',
        url='https://github.com/lordbean-git/reshade-shaders',
        branch='main',
        description='Quality-focused AA and effects, requires SweetFX',
        effects=(
            '256color.fx', 'ASSMAA.fx', 'BasicMotionBlur.fx', 'FSMAA.fx', 'HQAA.fx', 
            'HQAA1.7.fx', 'HQAALite.fx', 'HQLAA.fx', 'ImageSoften.fx', 'QXAA.fx', 'STAA.fx', 
            'SmartBrightnessBooster.fx', 'TSMAA.fx', 'TSMAA2.fx', 'XHQAA.fx', 
        ),
        requires=('Sweet FX',),
    ),
    ShaderRepository(
        key='LumeniteFX',
        url='https://github.com/umar-afzaal/LumeniteFX',
        branch='mainline',
        description='RTAO, LSAO, SSR, AnamorphicBloom',
        effects=(
            'lumenite_AnamorphicBloom.fx', 'lumenite_Kernel.fx', 'lumenite_LSAO.fx', 
            'lumenite_LSGI.fx', 'lumenite_PocketAO.fx', 'lumenite_PocketMV.fx', 
            'lumenite_SSSR.fx', 'lumenite_TRAA.fx', 
        ),
    ),
    ShaderRepository(
        key='LXAA',
        url='https://github.com/grebord/LXAA-Antialiasing-Shader',
        branch='main',
        description='Efficient FXAA v3 based anti-aliasing',
        effects=(
            'LXAA.fx', 
        ),
    ),
    ShaderRepository(
        key='METEOR',
        url='https://github.com/martymcmodding/METEOR',
        branch='main',
        description='ChromaticAberration, FilmGrain, Halftone, LongExposure, NVSharpen',
        effects=(
            'MartysMods_CHROMATICABERRATION.fx', 'MartysMods_FLOYDSTEINBERG.fx', 
            'MartysMods_HALFTONE.fx', 'MartysMods_LOCALLAPLACIAN.fx', 
            'MartysMods_LONGEXPOSURE.fx', 'MartysMods_NVSHARPEN.fx', 
            'MartysMods_SCENEWEAVER.fx', 'MartysMods_TODDYHANCER.fx', 
        ),
    ),
    ShaderRepository(
        key='murchFX',
        url='https://github.com/murchalloo/murchFX',
        branch='main',
        description='Assorted colour and lens effects',
        effects=(
            'ChannelMixer.fx', 'DepthToAddon.fx', 'DoubleExposure.fx', 
        ),
    ),
    ShaderRepository(
        key='OtisFX',
        url='https://github.com/FransBouma/OtisFX',
        branch='master',
        description='CinematicDOF, AdaptiveFog, Emphasize, DepthHaze',
        effects=(
            'AdaptiveFog.fx', 'CinematicDOF.fx', 'DepthDarkness.fx', 'DepthHaze.fx', 
            'DirectionalDepthBlur.fx', 'Emphasize.fx', 'GoldenRatio.fx', 'Heightfog.fx', 
            'MagicBorder.fx', 'MultiLUT.fx', 'PandaFX.fx', 
        ),
    ),
    ShaderRepository(
        key='Ptho-FX',
        url='https://github.com/PthoEastCoast/Ptho-FX',
        branch='main',
        description='DownsampleSSAA',
        effects=(
            'DownsampleSSAA.fx', 
        ),
    ),
    ShaderRepository(
        key='QD-OLED APL Fixer',
        url='https://github.com/DespairArdor/QD-OLED-APL-FIXER',
        branch='main',
        description='Emulates the EOTF Boost feature of QD-OLED monitors',
        effects=(
            'EOTF_Boost.fx', 
        ),
    ),
    ShaderRepository(
        key='QuarkFX',
        url='https://github.com/Zenteon/QuarkFX',
        branch='main',
        description='Archived ZenteonFX predecessor: 3D lighting and stylisation',
        effects=(
            'Quark_Continuity.fx', 'Quark_Fast_GI.fx', 'Quark_Film_Grain.fx', 
            'Quark_Local_Contrast.fx', 'Quark_Motion.fx', 'Quark_Xenon_Bloom.fx', 
        ),
    ),
    ShaderRepository(
        key='Rendepth',
        url='https://github.com/outmode/rendepth-reshade',
        branch='main',
        description='Stereoscopic 2D to 3D conversion',
        effects=(
            'Rendepth.fx', 
        ),
    ),
    ShaderRepository(
        key='RenoFX',
        url='https://github.com/clshortfuse/renofx',
        branch='main',
        description='HDR toolkit ported from RenoDX',
        effects=(
            'RenoFXHDRToolkit.fx', 'RenoFXHDRtoSDRCompatibilitySandwich.fx', 
        ),
    ),
    ShaderRepository(
        key='ReShade Optical Flow',
        url='https://github.com/martymcmodding/ReShade-Optical-Flow',
        branch='main',
        description='Optical flow motion vectors, requires qUINT',
        effects=(
            'qUINT_of.fx', 
        ),
        requires=('qUINT',),
    ),
    ShaderRepository(
        key='reshade-shaders by Barbatos',
        url='https://github.com/BarbatosAWLS/Reshade-Shaders',
        branch='main',
        description='GI, SSR, SSAO, XeGTAO, Deband, NVSharpen',
        effects=(
            'BaBa_DLAA-T.fx', 'BaBa_Deband.fx', 'BaBa_FakeHDR.fx', 'BaBa_Flow.fx', 
            'BaBa_Flow_Lite.fx', 'BaBa_GI.fx', 'BaBa_Launcher.fx', 'BaBa_MiAO.fx', 
            'BaBa_NeoSSAO.fx', 'BaBa_Outline.fx', 'BaBa_PHDR.fx', 'BaBa_SSR.fx', 
            'BaBa_SSR_Lite.fx', 'BaBa_Sharpen_NIS.fx', 'BaBa_Sharpen_Neural.fx', 
            'BaBa_Sharpen_Residual.fx', 'BaBa_VividTone.fx', 'BaBa_XeGTAO.fx', 
        ),
    ),
    ShaderRepository(
        key='ReshadeBUR',
        url='https://github.com/JakobPCoder/ReshadeBUR',
        branch='master',
        description='Bad Upscaling Replacer: better spatial upscaling with FSR1',
        effects=(
            'BUR.fx', 
        ),
    ),
    ShaderRepository(
        key='ReshadeMotionEstimation',
        url='https://github.com/JakobPCoder/ReshadeMotionEstimation',
        branch='main',
        description='Motion estimation library and effect',
        effects=(
            'MotionEstimation.fx', 
        ),
    ),
    ShaderRepository(
        key='ReshadeTFAA',
        url='https://github.com/JakobPCoder/ReshadeTFAA',
        branch='main',
        description='Temporal AA add-on, requires iMMERSE LAUNCHPAD',
        effects=(
            'TFAA.fx', 
        ),
        requires=('iMMERSE',),
    ),
    ShaderRepository(
        key='RSJankShaders',
        url='https://github.com/Matsilagi/RSJankShaders',
        branch='main',
        description='Ported Shadertoy and misc effects',
        effects=(
            'BadBloomPS2.fx', 'BadBloomPS2_HDR.fx', 'NFSMW.fx', 'PipBoy.fx', 'QuakeSky.fx', 
            'RetroFog.fx', 'SkyReplacer.fx', 'TrooCullers.fx', 'ditherps1_new.fx', 
        ),
    ),
    ShaderRepository(
        key='RSUnityShaders',
        url='https://github.com/Matsilagi/RSUnityShaders',
        branch='main',
        description='Effects ported from Unity, RetroTV',
        effects=(
            '3DBinary.fx', '3DComputer.fx', '3DMatrix.fx', 'Blizzard2D.fx', 'BluePrint.fx', 
            'DarkbringerRetro.fx', 'DigitalMatrix.fx', 'DitheringMegapack.fx', 'EasyVHS.fx', 
            'Glitch2.fx', 'GraphicsAdapterPro.fx', 'HexagonBlack.fx', 'OilPaint.fx', 
            'OilPaintHQ.fx', 'PSXEffects.fx', 'Paper.fx', 'Paper2.fx', 'Paper3.fx', 'Rain.fx', 
            'Rain2D.fx', 'RetroTV.fx', 'SEBloom.fx', 'SimpleDithering.fx', 'TapeNoiseVHS.fx', 
            'VHSProModern.fx', 'VHSProOld.fx', 'WaterDrop.fx', 'naturalCRT.fx', 
        ),
    ),
    ShaderRepository(
        key='SHADERDECK',
        url='https://github.com/IAmTreyM/SHADERDECK',
        branch='main',
        description='Film emulation, FSR1 upscaling',
        effects=(
            'ATMOSPHERE.fx', 'FILMDECK.fx', 'FSR1_2X.fx', 
        ),
    ),
    ShaderRepository(
        key='Shaders by brussell',
        url='https://github.com/brussell1/Shaders',
        branch='master',
        description='EyeAdaption, UIDetect',
        effects=(
            'AreaCopy.fx', 'AreaDiscard.fx', 'EyeAdaption.fx', 'UIDetect.fx', 
        ),
    ),
    ShaderRepository(
        key='Shades',
        url='https://github.com/JakobPCoder/Reshade-Shades',
        branch='main',
        description='TFAA temporal anti-aliasing, requires a depth buffer and iMMERSE LAUNCHPAD',
        effects=(
            'shades_TFAA.fx', 
        ),
        requires=('iMMERSE',),
    ),
    ShaderRepository(
        key='shaman ReShade Shaders',
        url='https://github.com/thatshaman/ReShadeShaders',
        branch='main',
        description='Custom effects by thatshaman',
        effects=(
            'that_shaman_2bpp.fx', 'that_shaman_chromakey.fx', 
            'that_shaman_chromakey_(legacy).fx', 'that_shaman_depthmask.fx', 
            'that_shaman_multirender.fx', 
        ),
    ),
    ShaderRepository(
        key='Smart Vibrance',
        url='https://github.com/aston89/Smart-vibrance-for-reshade',
        branch='main',
        description='Vibrance that spares already saturated colours',
        effects=(
            'Smart_Vibrance.fx', 'Smart_Vibrance_PRO.fx', 'Smart_Vibrance_Plus.fx', 
        ),
    ),
    ShaderRepository(
        key='smolbbsoopshaders',
        url='https://github.com/smolbbsoop/smolbbsoopshaders',
        branch='main',
        description='HDR to SDR converter, RadialBlur',
        effects=(
            'smolbbsoop_HDR_Converter.fx', 'smolbbsoop_RadialBlur.fx', 
        ),
    ),
    ShaderRepository(
        key='verfx Shaders',
        url='https://github.com/vertver/verfx',
        branch='main',
        description='Faithful NTSC and retro filters',
        effects=(
            'faithful_composite_decode.fx', 'faithful_composite_encode.fx', 'faithful_ntsc.fx', 
        ),
    ),
    ShaderRepository(
        key='vort_Shaders',
        url='https://github.com/vortigern11/vort_Shaders',
        branch='main',
        description='Static and Motion effects',
        effects=(
            'vort_Motion.fx', 'vort_Static.fx', 
        ),
    ),
    ShaderRepository(
        key='VRToolkit',
        url='https://github.com/retroluxfilm/reshade-vrtoolkit',
        branch='main',
        description='VR HMD clarity and sharpness',
        effects=(
            'VRToolkit.fx', 
        ),
    ),
    ShaderRepository(
        key='Warp-FX',
        url='https://github.com/Radegast-FFXIV/Warp-FX',
        branch='master',
        description='Swirl, TinyPlanet, ZigZag, Ripple, Wave',
        effects=(
            'BulgePinch.fx', 'Drunk.fx', 'RadialSlitScan.fx', 'Ripple.fx', 'SlitScan.fx', 
            'SplicedRadials.fx', 'Swirl.fx', 'TinyPlanet.fx', 'Wave.fx', 'ZigZag.fx', 
        ),
    ),
    ShaderRepository(
        key='Zackin5 Misc Shaders',
        url='https://github.com/Zackin5/Misc-ReShade-Shaders',
        branch='master',
        description='Night vision and thermal vision effects',
        effects=(
            'AppleIIPixels.fx', 'BRDF.fx', 'CRT-Lottes.fx', 'DesaturateDepth.fx', 
            'Loose-Connection.fx', 'NTSC.fx', 'NTSCDecoder.fx', 'Signal.fx', 
            'VHS-Dee-Liteyears-Gaussian.fx', 'VHS-Dee-Liteyears-Lerp.fx', 
            'VHS-Dee-Liteyears.fx', 'nvg_alepap.fx', 'retroshader.fx', 
        ),
    ),
    ShaderRepository(
        key='ZealShaders',
        url='https://github.com/bituq/ZealShaders',
        branch='master',
        description='Collection of personal effects',
        effects=(
            'AdaptiveRim.fx', 
        ),
    ),
    ShaderRepository(
        key='ZenteonFX',
        url='https://github.com/Zenteon/ZenteonFX',
        branch='main',
        description='TurboGI, XenonBloom, SSAO, LocalContrast',
        effects=(
            'BETA_ZenRCAO.fx', 'Zenteon_ATA.fx', 'Zenteon_FilmGrain.fx', 
            'Zenteon_Framework.fx', 'Zenteon_LocalContrast.fx', 'Zenteon_Motion.fx', 
            'Zenteon_PaletteMap.fx', 'Zenteon_SSAO_History.fx', 'Zenteon_Sharpen.fx', 
            'Zenteon_TurboGI.fx', 'Zenteon_XenonBloom.fx', 
        ),
    ),
)

REPOSITORIES_BY_KEY: dict[str, ShaderRepository] = {
    repository.key: repository for repository in REPOSITORIES
}


def resolve_repository_keys(keys) -> list[str]:
    """Expand repository dependencies, preserving order and avoiding cycles."""

    result: list[str] = []
    pending: list[str] = list(keys)

    while pending:
        key = pending.pop(0)

        if key in result or key not in REPOSITORIES_BY_KEY:
            continue

        result.append(key)
        pending.extend(REPOSITORIES_BY_KEY[key].requires)

    return result


def repository_effects(key: str) -> tuple[str, ...]:
    repository = REPOSITORIES_BY_KEY.get(key)

    if repository is None:
        return ()

    return repository.effects
