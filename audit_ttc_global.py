import ast
import importlib
import json
import os
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime

BASE_URL = "http://127.0.0.1:801"

# Hipoteses que o avaliador cientifico vai tentar provar no codigo-fonte
EVIDENCE_PATTERNS = {
    "Deteccao / Marcos Faciais": ["mediapipe", "FaceMesh", "landmarks", "468", "478"],
    "Visao Computacional / Frames": ["cv2", "VideoCapture", "imread", "resize"],
    "Interpolacao / Super-Amostragem": ["spline", "BSpline", "interp", "scipy"],
    "Sinal Fisiologico / rPPG": ["rppg", "photoplethysm", "chrom", "pos_alg", "pulse"],
    "Criptografia / Cofre Local": ["fernet", "cryptography", "VaultUhnw", "encrypt"],
    "Relatorios / Dossies": ["reportlab", "SimpleDocTemplate", "Canvas", "plotly", "matplotlib"],
    "Telemetria / Auditoria": ["client-log", "audit", "telemetry", "monitor_maestro"],
}

REQUIRED_LIBS = [
    ("fastapi", "FastAPI"),
    ("uvicorn", "Uvicorn"),
    ("cv2", "OpenCV"),
    ("mediapipe", "MediaPipe"),
    ("numpy", "NumPy"),
    ("scipy", "SciPy"),
    ("cryptography", "Cryptography"),
    ("reportlab", "ReportLab"),
    ("matplotlib", "Matplotlib"),
    ("plotly", "Plotly"),
]

def scan_source_evidence(root_dir):
    findings = {k: [] for k in EVIDENCE_PATTERNS}
    py_files = []
    ignore_dirs = {".git", "__pycache__", "venv", ".venv", "node_modules", "site-packages"}

    for dirpath, dirnames, filenames in os.walk(root_dir):
        dirnames[:] = [d for d in dirnames if d not in ignore_dirs]
        for fname in filenames:
            if fname.endswith((".py", ".html", ".js")):
                full = os.path.join(dirpath, fname)
                py_files.append(full)
                try:
                    with open(full, "r", encoding="utf-8", errors="ignore") as f:
                        content = f.read()
                    lower = content.lower()
                    for hypothesis, tokens in EVIDENCE_PATTERNS.items():
                        hits = [t for t in tokens if t.lower() in lower]
                        if hits:
                            rel = os.path.relpath(full, root_dir)
                            findings[hypothesis].append((rel, hits))
                except Exception:
                    pass

    return len(py_files), findings

def probe_route(path, method="GET", payload=None):
    url = f"{BASE_URL}{path}"
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    headers = {"Content-Type": "application/json"} if payload is not None else {}
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=4) as resp:
            ms = (time.perf_counter() - t0) * 1000
            body = resp.read()
            return resp.status, ms, len(body), "OK"
    except urllib.error.HTTPError as e:
        ms = (time.perf_counter() - t0) * 1000
        return e.code, ms, 0, f"HTTP {e.code}"
    except Exception as e:
        ms = (time.perf_counter() - t0) * 1000
        return None, ms, 0, str(e)

def benchmark_math_engine():
    results = {}
    try:
        import numpy as np
        t0 = time.perf_counter()
        a = np.random.rand(512, 512)
        b = np.random.rand(512, 512)
        _ = a @ b
        results["numpy_matmul_512_ms"] = round((time.perf_counter() - t0) * 1000, 2)
    except Exception as e:
        results["numpy_error"] = str(e)

    try:
        import numpy as np
        from scipy.interpolate import CubicSpline
        x = np.linspace(0, 10, 468)
        y = np.sin(x)
        t0 = time.perf_counter()
        cs = CubicSpline(x, y)
        _ = cs(np.linspace(0, 10, 10000))
        results["scipy_spline_10k_ms"] = round((time.perf_counter() - t0) * 1000, 2)
    except Exception as e:
        results["scipy_error"] = str(e)

    return results

def main():
    root = os.getcwd()
    print("=" * 74)
    print("  DUE DILIGENCE CIENTIFICA (SIMULACAO DE AUDITORIA DE COMPRA)")
    print("  Alvo: THIERRY_TECH_CORE_2026 | Avaliador: Perfil Tecnico/Cientifico")
    print(f"  Data: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | Host: {BASE_URL}")
    print("=" * 74)

    # 1. Procurando evidencias no codigo
    total_files, findings = scan_source_evidence(root)
    print(f"\n[1] VARREDURA DE CODIGO ({total_files} arquivos .py/.html/.js inspecionados)")
    proven_hypotheses = 0
    missing_hypotheses = []
    for hyp, matches in findings.items():
        if matches:
            proven_hypotheses += 1
            sample_file, sample_hits = matches[0]
            print(f"  [EVIDENCIA OK] {hyp:<34} -> {len(matches)} arq. | ex: {sample_file} ({', '.join(sample_hits[:3])})")
        else:
            missing_hypotheses.append(hyp)
            print(f"  [SEM PROVA  ] {hyp:<34} -> nenhuma ocorrencia encontrada no codigo")

    # 2. Verificando ambiente e reprodutibilidade
    print("\n[2] REPRODUTIBILIDADE DE AMBIENTE (DEPENDENCIAS)")
    libs_ok = 0
    for mod, label in REQUIRED_LIBS:
        try:
            m = importlib.import_module(mod)
            ver = getattr(m, "__version__", "ok")
            libs_ok += 1
            print(f"  [OK] {label:<16} v{ver}")
        except ImportError:
            print(f"  [FALTA] {label:<14} nao importavel neste Python")

    # 3. Teste de capacidade matematica local
    print("\n[3] PROVA DE CALCULO CIENTIFICO LOCAL (BENCHMARK)")
    bench = benchmark_math_engine()
    for k, v in bench.items():
        print(f"  - {k}: {v}")

    # 4. Inspecao de ativos de demonstracao
    print("\n[4] ATIVOS DE DEMONSTRACAO E EVIDENCIA VISUAL")
    videos = [
        os.path.join("static", "video", "demonstracao_pt.mp4"),
        os.path.join("static", "video", "demonstracao_en.mp4"),
    ]
    vids_ok = 0
    for vp in videos:
        if os.path.exists(vp):
            mb = os.path.getsize(vp) / (1024 * 1024)
            vids_ok += 1
            print(f"  [OK] {vp} ({mb:.2f} MB)")
        else:
            print(f"  [FALTA] {vp}")

    # 5. Telemetria e rotas ao vivo
    print("\n[5] TELEMETRIA E SERVICO AO VIVO (PORTA 801)")
    routes_ok = 0
    for path in ["/painel", "/video-demo/pt", "/video-demo/en"]:
        code, ms, nbytes, msg = probe_route(path, "GET")
        ok = code in (200, 206, 304)
        if ok:
            routes_ok += 1
        print(f"  [{'OK' if ok else '!!'}] GET {path:<18} status={code} latencia={ms:.1f}ms bytes={nbytes} ({msg})")

    code, ms, nbytes, msg = probe_route("/api/v1/client-log", "POST", {"probe": "scientific_due_diligence"})
    print(f"  [{'OK' if code in (200, 201, 204) else '!!'}] POST /api/v1/client-log status={code} latencia={ms:.1f}ms ({msg})")

    # 6. Veredito do auditor
    print("\n" + "-" * 74)
    print("  PARECER DO AVALIADOR (O QUE ESTA PROVADO vs. O QUE FALTA PROVAR)")
    print("-" * 74)
    print(f"  - Hipoteses com lastro em codigo: {proven_hypotheses}/{len(EVIDENCE_PATTERNS)}")
    print(f"  - Bibliotecas disponiveis:        {libs_ok}/{len(REQUIRED_LIBS)}")
    print(f"  - Videos de demonstracao:         {vids_ok}/{len(videos)}")
    print(f"  - Rotas ativas na porta 801:      {routes_ok}/3")

    if missing_hypotheses:
        print("\n  Pontos que um comprador/cientista vai cobrar na mesa de negociacao:")
        for m in missing_hypotheses:
            print(f"    * Sem evidencia direta no codigo para: {m}")
    else:
        print("\n  Todas as categorias-chave tiveram lastro textual no codigo.")

    print("\n  Nota de auditoria: este script verifica lastro e execucao; nao substitui")
    print("  validacao clinica, dataset de referencia nem teste de erro (MAE/RMSE).")
    print("=" * 74)

if __name__ == "__main__":
    main()