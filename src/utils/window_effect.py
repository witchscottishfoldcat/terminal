import ctypes
from ctypes import wintypes


class ACCENT_POLICY(ctypes.Structure):
    _fields_ = [
        ("AccentState", ctypes.c_int),
        ("AccentFlags", ctypes.c_int),
        ("GradientColor", ctypes.c_int),
        ("AnimationId", ctypes.c_int)
    ]

class WINDOWCOMPOSITIONATTRIBDATA(ctypes.Structure):
    _fields_ = [
        ("Attribute", ctypes.c_int),
        ("Data", ctypes.c_void_p), # Relaxed to void pointer
        ("SizeOfData", ctypes.c_int)
    ]

class WindowEffect:
    """Windows Acrylic Blur Effect Manager"""
    
    def __init__(self):
        self.user32 = ctypes.windll.user32
        self.SetWindowCompositionAttribute = self.user32.SetWindowCompositionAttribute
        self.SetWindowCompositionAttribute.argtypes = (wintypes.HWND, ctypes.POINTER(WINDOWCOMPOSITIONATTRIBDATA))
        self.SetWindowCompositionAttribute.restype = ctypes.c_int

    def set_acrylic_effect(self, hwnd, gradient_color: str = None, opacity: float = 0.8):
        """
        Set the acrylic blur effect for a specific window.
        """
        accent = ACCENT_POLICY()
        accent.AccentState = 3 # ACCENT_ENABLE_ACRYLICBLURBEHIND
        accent.AccentFlags = 0
        
        if gradient_color is None:
             alpha = int(opacity * 255)
             accent.GradientColor = (alpha << 24) | (0x000000)
        else:
             r = int(gradient_color[1:3], 16)
             g = int(gradient_color[3:5], 16)
             b = int(gradient_color[5:7], 16)
             alpha = int(opacity * 255)
             accent.GradientColor = (alpha << 24) | (b << 16) | (g << 8) | r

        data = WINDOWCOMPOSITIONATTRIBDATA()
        data.Attribute = 19 # WCA_ACCENT_POLICY
        # Cast the pointer to void_p
        data.Data = ctypes.cast(ctypes.pointer(accent), ctypes.c_void_p)
        data.SizeOfData = ctypes.sizeof(accent)
        
        self.SetWindowCompositionAttribute(int(hwnd), ctypes.byref(data))
