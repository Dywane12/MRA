# Publish on GitHub Pages

1. Extract the repository ZIP. Create an empty GitHub repository named `adaptive-training-replication` under your account. Choose a visibility that supports Pages and follows course requirements. Do not upload the private Scopus data.
2. From the extracted repository root in Git Bash or a terminal, run:

   ```bash
   git init -b main
   git add .
   git status --short
   git commit -m "Add bibliometric replication package and Quarto site"
   git remote add origin https://github.com/YOUR-USERNAME/adaptive-training-replication.git
   git push -u origin main
   ```

   Review `git status --short` before committing. Keep `.github/workflows/pages.yml` in the repository. If GitHub asks for credentials, authenticate via your normal GitHub client or GitHub CLI.

3. Go to **Settings → Pages → Build and deployment → Source → GitHub Actions**. Open **Actions → Reproduce and publish Quarto → Run workflow** on `main` if the initial push did not deploy.
4. When **deploy** succeeds, open the Pages URL from the deployment summary. Verify the four pages and both keyword maps. The standard project URL is `https://YOUR-USERNAME.github.io/adaptive-training-replication/`.
5. Submit both the repository URL and the Pages URL.

The workflow uses [Quarto](https://quarto.org/docs/publishing/github-pages.html) and GitHub's Pages deployment actions. It runs only the public replay, so it does not need Scopus credentials.
