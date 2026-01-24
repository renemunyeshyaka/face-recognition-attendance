# Dev Tips

Helpful notes for local development.

- Proxy: [frontend/src/setupProxy.js](frontend/src/setupProxy.js) forwards `/api` to `http://localhost:5000`. In dev, call `/api/...` without a host.
- Axios client: [frontend/src/api/client.js](frontend/src/api/client.js) injects the `Authorization` header and auto-clears session on 401.
- Token validation: [frontend/src/utils/auth.js](frontend/src/utils/auth.js) checks JWT expiry and provides `clearSession()`.
- Router: Use `RouterProvider` with v7 future flags in [frontend/src/App.jsx](frontend/src/App.jsx) for cleaner routing and fewer warnings.
- Backend env: `python-dotenv` auto-loads variables via `load_dotenv()` in [backend/app.py](backend/app.py).
- Python venv: Activate with `source backend/.venv/bin/activate` before running the backend.
