# GitHub Upload Guide

This guide assumes you are using Windows, VS Code, and PowerShell.

## Goal

Upload the project to GitHub so it can be shown as a portfolio project.

Recommended repository name:

```text
drive-thru-order-intelligence-engine
```

## Part 1: Prepare the Folder

1. Put the final project folder somewhere easy to find, such as:

```text
C:\Users\DELL\Downloads\Driv-Thru-v5-1\drive_thru_order_intelligence_engine_v5_1
```

2. Open the folder in VS Code.

3. Confirm you can see these files:

```text
README.md
streamlit_app.py
requirements.txt
src
data
tests
docs
screenshots
```

## Part 2: Test Before Uploading

Open VS Code terminal and run:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run streamlit_app.py
```

If the app opens in your browser, the project is working.

Stop Streamlit with:

```text
Ctrl + C
```

## Part 3: Create Screenshots

1. Run the app.
2. Test the recommended demo inputs.
3. Use `Win + Shift + S`.
4. Save screenshots into:

```text
screenshots
```

Use these filenames:

```text
main_demo.png
typo_handling.png
french_english_order.png
double_cheeseburger_typo.png
evaluation_metrics.png
```

## Part 4: Create a GitHub Repository

1. Go to GitHub.
2. Click the `+` icon.
3. Click `New repository`.
4. Repository name:

```text
drive-thru-order-intelligence-engine
```

5. Description:

```text
Menu-aware drive-thru order parsing prototype that converts messy customer speech-style text into structured POS-ready JSON.
```

6. Choose Public or Private.

Public is better for portfolio use.

7. Do not add README on GitHub because the project already has one.

8. Click `Create repository`.

## Part 5: Upload Using VS Code Terminal

In VS Code terminal, make sure you are inside the project folder.

Run:

```powershell
git init
git status
```

Add all files:

```powershell
git add .
```

Commit:

```powershell
git commit -m "Initial commit: drive-thru order intelligence engine"
```

Rename branch to main:

```powershell
git branch -M main
```

Connect to GitHub:

```powershell
git remote add origin https://github.com/YOUR-USERNAME/drive-thru-order-intelligence-engine.git
```

Push:

```powershell
git push -u origin main
```

Replace `YOUR-USERNAME` with your real GitHub username.

## Part 6: Check GitHub

After pushing:

1. Refresh the GitHub repository page.
2. Confirm the README appears.
3. Confirm screenshots appear inside the screenshots folder.
4. Confirm the project files are visible.

## Part 7: Optional Streamlit Deployment

Later, you can deploy it using Streamlit Community Cloud.

Basic steps:

1. Push the project to GitHub.
2. Go to Streamlit Community Cloud.
3. Connect GitHub.
4. Select this repository.
5. Main file path:

```text
streamlit_app.py
```

6. Deploy.

## Common Mistakes

### Mistake 1: Uploading the wrong folder

Make sure you upload the folder that contains:

```text
README.md
streamlit_app.py
requirements.txt
```

Not the parent folder that only contains another folder.

### Mistake 2: Forgetting requirements.txt

Streamlit needs `requirements.txt` to install dependencies.

### Mistake 3: Uploading the venv folder

Do not upload the virtual environment folder. The `.gitignore` file should prevent this.

### Mistake 4: Screenshots not showing

Make sure the screenshot path in README matches the real file path.

Example:

```markdown
![Typo Handling](screenshots/typo_handling.png)
```

The file must really be here:

```text
screenshots/typo_handling.png
```
