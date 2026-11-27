# Deploy steps
1. Create an empty GitHub repo named `bidm-bi-app` (no README).
2. In this folder:
   git remote add origin https://github.com/<user>/bidm-bi-app.git
   git push -u origin main
3. Go to https://share.streamlit.io -> Sign in with GitHub -> Create app -> repo `bidm-bi-app`, branch `main`, file `app.py` -> Deploy.
4. Paste the live URL in README.md, take a screenshot into docs/screenshot.png, then:
   git add . && git commit -m "docs: add live URL and screenshot" && git push
