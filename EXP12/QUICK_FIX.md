# EXP12 Quick Fix Guide

## If you see "Model not loaded" error:

### Option 1: Use Existing Fixed Models (Recommended)
The models are already fixed and ready to use. Just start the portal:
```bash
python DL_Portal/app.py
```

### Option 2: Regenerate Models
If models are missing or corrupted:
```bash
cd EXP12
python train_model.py
```
This takes ~5 minutes and creates:
- `enc_model.keras`
- `dec_model.keras`
- `translation_model.keras`

### Option 3: Verify Fix
Test that everything works:
```bash
python verify_exp12_fix.py
```

## Quick Test
```bash
cd EXP12
python test_translation.py
```

## What Was Fixed?
- ✅ Converted models from `.h5` to `.keras` format
- ✅ Updated portal to load `.keras` files
- ✅ Fixed TensorFlow 2.21 compatibility issues
- ✅ All models load successfully

## Need Help?
See `EXP12/README.md` for detailed documentation.
