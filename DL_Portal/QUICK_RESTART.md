# 🚀 Quick Restart Guide

## To See the New Minecraft Theme:

### Step 1: Stop the Old Server
In your terminal where Flask is running, press:
```
Ctrl + C
```

### Step 2: Start the New Server

**Option A - Windows:**
```bash
cd DL_Portal
restart.bat
```

**Option B - Manual:**
```bash
cd DL_Portal
python app.py
```

### Step 3: Clear Browser Cache
1. Open your browser
2. Press `Ctrl + Shift + R` (Windows) or `Cmd + Shift + R` (Mac)
3. Or press `F5` multiple times

### Step 4: Visit the New Theme
```
http://localhost:5000
```

---

## 🎮 What You Should See:

✅ **Pixel Font** - Press Start 2P retro gaming font  
✅ **Minecraft Colors** - Diamond cyan, gold, emerald  
✅ **Blocky Buttons** - 3D Minecraft-style buttons  
✅ **Floating Blocks** - Animated background blocks  
✅ **"DL LAB" Logo** - With animated cube icon  

---

## 🐛 Still Seeing Old UI?

### Try These:

1. **Hard Refresh Browser:**
   - Chrome/Edge: `Ctrl + Shift + Delete` → Clear cache
   - Firefox: `Ctrl + Shift + Delete` → Clear cache
   - Then reload: `Ctrl + Shift + R`

2. **Check Server Output:**
   Look for this in terminal:
   ```
   ✓ Server ready - models load when first requested
   🚀 Server running at: http://localhost:5000
   ```

3. **Try Different Port:**
   Edit `app.py` line at bottom:
   ```python
   app.run(debug=False, host='0.0.0.0', port=5001)  # Change to 5001
   ```
   Then visit: `http://localhost:5001`

4. **Check Files Exist:**
   ```bash
   cd DL_Portal
   dir templates\index_minecraft.html
   dir static\css\minecraft-theme.css
   dir static\css\cube-loader.css
   dir static\js\cube-loader.js
   ```

5. **Open in Incognito/Private Window:**
   - Chrome: `Ctrl + Shift + N`
   - Firefox: `Ctrl + Shift + P`
   - Edge: `Ctrl + Shift + N`

---

## 📝 Verify Route Change

Check `DL_Portal/app.py` has this:
```python
@app.route('/')
def home():
    return render_template('index_minecraft.html')  # ← Should be this

@app.route('/classic')
def home_classic():
    return render_template('index.html')  # ← Old theme here
```

---

## 🎯 Quick Test

After restarting, you should see:
- **Title:** "🎮 Deep Learning Lab - Minecraft Edition"
- **Font:** Pixelated retro gaming font
- **Colors:** Cyan, gold, emerald theme
- **Background:** Floating gray blocks

If you see smooth fonts and gradient colors, you're still on the old theme!

---

## 💡 Pro Tip

To switch between themes:
- **New Minecraft Theme:** `http://localhost:5000`
- **Classic Theme:** `http://localhost:5000/classic`

---

**Need more help? Check the terminal output for errors!**
