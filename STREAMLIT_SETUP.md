# Streamlit Setup & Troubleshooting

## Quick Start

To start Streamlit independently:
```bash
./run-streamlit.sh
```

Or as part of all services:
```bash
./run.sh
```

## Configuration

Streamlit is configured via `.streamlit/config.toml`:
- **Port**: 8501
- **CORS**: Enabled (for iframe embedding)
- **Headless**: true (no auto-browser open)
- **Address**: 0.0.0.0 (accessible from network)

## Troubleshooting

### 404 Error when accessing Streamlit

If you get a 404 error:

1. **Check if Streamlit is running:**
   ```bash
   ps aux | grep streamlit
   ```

2. **Restart Streamlit:**
   ```bash
   pkill -f "streamlit run"
   cd streamlit
   source .venv/bin/activate
   streamlit run app.py
   ```

3. **Verify port 8501 is available:**
   ```bash
   lsof -i :8501
   ```

4. **Check Streamlit logs:**
   ```bash
   tail -f /tmp/streamlit.log
   ```

### Iframe Loading Issues

The frontend loads Streamlit via iframe at `http://localhost:8501/`

- Make sure CORS is enabled in Streamlit config
- Check browser console for CORS errors
- Verify Streamlit health endpoint: `curl http://localhost:8501/_stcore/health`

### Dependencies

Streamlit requires:
- `streamlit>=1.39`
- `pandas>=2.2`
- `requests>=2.32`

Install with:
```bash
cd streamlit
source .venv/bin/activate
pip install -r requirements.txt
```

## Accessing Streamlit

- **Via Frontend**: Go to "Streamlit" tab in Imperium (http://localhost:5173)
- **Directly**: http://localhost:8501
- **API Health**: http://localhost:8501/_stcore/health

