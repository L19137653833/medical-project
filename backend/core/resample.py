import SimpleITK as sitk

def resample_image(image, new_spacing=[1.0, 1.0, 1.0]):
    """
    将影像重采样到统一 spacing
    """
    original_spacing = image.GetSpacing()
    original_size = image.GetSize()

    new_size = [
        int(round(original_size[i] * (original_spacing[i] / new_spacing[i])))
        for i in range(3)
    ]

    resampler = sitk.ResampleImageFilter()
    resampler.SetOutputSpacing(new_spacing)
    resampler.SetSize(new_size)
    resampler.SetInterpolator(sitk.sitkLinear)

    return resampler.Execute(image)
