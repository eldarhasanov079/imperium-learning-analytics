# Option B – Git & Branch Collaboration (GitHub)

This guide explains how to collaborate through Git branches on your team’s GitHub repository. Each teammate works on their own branch and merges updates into main through Pull Requests (PRs). This method is best for teams comfortable with Git and version control.

---

## 1. Complete the environment setup [Each teammate]

All team members must follow **all steps** described in [`Setup/SETUP_ENVIRONMENT.md`](SETUP_ENVIRONMENT.md)

This includes:
- Installing **Python** and **Git**  
- **Cloning** your team’s repository  
- Creating and activating a **virtual environment** (`myvenv`)  
- Installing dependencies from `requirements.txt`  
- Adding the **`.env`** file to the root of the repo  
- Downloading and placing the **dataset** in the `data/` folder  

---

## 2. Create a new branch for your work [Each teammate]

Each time you start a new task or feature (for example, exploring a dataset, cleaning data, or building a chart), create a new branch from the latest version of main.

1. Open a terminal inside your team’s repository folder 
   (make sure your `myvenv` environment is activated)

2. Run these commands:
```bash
# Always start from the latest version of main
git checkout main
git pull origin main    # ← Make sure you have the newest changes from your teammates

# Then create and switch to a new branch for your task
git checkout -b yourname-task-name   # e.g., John-data-cleaning

# Publish it to GitHub (sets upstream)
git push -u origin yourname-task-name
```

💡 Tip: Always run _git pull origin main_ before creating a new branch or starting new work.
This ensures your branch includes the latest updates from your teammates and avoids future merge conflicts.

---

## 3️. Work locally on your branch [Each teammate]

You can work on your branch using either:

- **Visual Studio Code** → [Download here](https://code.visualstudio.com/download)  
- **JupyterLab** → launch it from your terminal with:
  ```bash
  jupyter lab
  ```
- Any other tool of your choice

## 4. Saves your changes. Add, commit, and push changes to GitHub. [Each teammate]

Once you finish a chunk of work or your notebook runs cleanly:

```bash
# Check which files changed
git status

# Make sure the output says:
# On branch yourname-task-name
# (If it says "main" instead, switch to your branch)
git checkout yourname-task-name
git status

# Stage all changes (or specify files individually)
git add .     # or git add notebooks/explore.ipynb scripts/clean_data.py

# Commit with a clear message describing your work
git commit -m "Cleaned attendance data and added summary plots"

# Push to your current branch on GitHub
git push
```
💡 Always push to your own branch, never directly to main.

## 5️. Open a Pull Request (PR) to merge into main [Each teammate]

1. Go to your team’s repo on GitHub.
2. GitHub will suggest: “Compare & pull request” for your branch — click it.
3. Add a short title and description explaining your changes.
4. (optional) Assign one or more teammates as reviewers.
5. Click Create pull request.

After a teammate reviews and approves your PR, it can be safely merged into main.

## 6️. Review, resolve conflicts, and merge [Each teammate]
### If there are no conflicts:

1. Click Merge pull request → Confirm merge.
2. Once your PR is merged, GitHub will offer to delete the branch. This only cleans up the old branch, your work remains safely in main. You can always create a new branch later for your next task.

### If there are merge conflicts:
#### Option A - Fix via GitHub (simplest for small text files)

1. GitHub shows a “Resolve conflicts” button.
2. Edit between <<<<<<<, =======, and >>>>>>> markers to keep the correct version.
3. Click Mark as resolved → Commit merge → Merge pull request.

#### Option B - Fix locally (recommended for notebooks or big edits)
```bash
# Update your local main branch
git checkout main
git pull origin main

# Switch back to your branch and merge main into it
git checkout yourname-task-name
git merge main

# Fix conflicts in VS Code or Jupyter
# For .ipynb files, open and re-save the correct version

# Stage and commit resolved files
git add .
git commit -m "Resolve merge conflicts with main"
git push
```
Then return to your PR; it should now be mergeable. You don’t need to open a new Pull Request after resolving merge conflicts. 

## 7️. Next tasks [Each teammate]

When you start a new piece of work,  **repeat steps 2 to 6**: create a new branch, make your changes, push them, and open a new Pull Request to merge them into `main`.



