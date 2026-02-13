# Breast Cancer Classification & Survival Analyzer

AI-powered platform for breast cancer histopathology image classification, tumor segmentation, survival prediction, and automated medical report generation.

## Architecture

```
┌──────────────────────────────────────────────────────────────────┐
│                        Frontend (React)                         │
│  ┌──────────┐  ┌──────────────┐  ┌──────────┐  ┌────────────┐  │
│  │  Upload   │  │  Classify    │  │ Survival │  │  Reports   │  │
│  │  Images   │  │  Results     │  │  Curves  │  │  Viewer    │  │
│  └──────────┘  └──────────────┘  └──────────┘  └────────────┘  │
├──────────────────────────────────────────────────────────────────┤
│                   Admin Dashboard (React)                        │
│  ┌──────────┐  ┌──────────────┐  ┌──────────┐  ┌────────────┐  │
│  │ MLOps    │  │ Fine-Tuning  │  │  Model   │  │ Monitoring │  │
│  │Dashboard │  │  Console     │  │ Registry │  │  & Metrics │  │
│  └──────────┘  └──────────────┘  └──────────┘  └────────────┘  │
├──────────────────────────────────────────────────────────────────┤
│                     FastAPI Backend                               │
│  ┌──────────┐  ┌──────────────┐  ┌──────────┐  ┌────────────┐  │
│  │  Auth    │  │  Analysis    │  │  Admin   │  │  Celery    │  │
│  │  API     │  │  Pipeline    │  │  API     │  │  Workers   │  │
│  └──────────┘  └──────────────┘  └──────────┘  └────────────┘  │
├──────────────────────────────────────────────────────────────────┤
│                       AI Models                                  │
│  ┌──────────┐  ┌──────────────┐  ┌──────────┐  ┌────────────┐  │
│  │ ViT +    │  │  SAM2 Tumor  │  │  Cox PH  │  │ LLaMA +   │  │
│  │ Qwen VL  │  │  Segmenter   │  │ Survival │  │ Qwen LLM  │  │
│  └──────────┘  └──────────────┘  └──────────┘  └────────────┘  │
├──────────────────────────────────────────────────────────────────┤
│  MLflow  │  Prometheus  │  Grafana  │  PostgreSQL  │  Redis    │
└──────────────────────────────────────────────────────────────────┘
```

## Features

### Clinical Application
- **Image Classification** — Ensemble of ViT-B/16 + Qwen2.5-VL for benign/malignant classification
- **Tumor Segmentation** — SAM2 (Segment Anything Model 2) with automatic tumor center detection and morphological feature extraction
- **Survival Prediction** — Cox Proportional Hazards + evidence-based baseline estimates with Kaplan-Meier curves
- **AI Report Generation** — Structured medical reports via LLaMA 3.2 and Qwen2.5 with template fallback

### MLOps & Admin
- **Model Registry** — Version, activate, and track deployed models
- **Fine-Tuning Console** — LoRA/PEFT fine-tuning for LLaMA and Qwen with configurable hyperparameters
- **Experiment Tracking** — MLflow + Weights & Biases integration
- **System Monitoring** — Real-time CPU/GPU/RAM metrics, model health checks, Prometheus + Grafana

### Technical
- **FastAPI** backend with async SQLAlchemy, JWT auth, and OpenAPI docs
- **Celery** workers for background training and batch processing
- **Docker Compose** full-stack deployment (API, frontend, admin, DB, Redis, MLflow, Prometheus, Grafana)
- **React** web app with responsive mobile-first design

## AI Models

| Model | Purpose | Integration |
|-------|---------|-------------|
| **LLaMA 3.2 (8B)** | Medical report generation | llama-cpp-python (GGUF) |
| **Qwen2.5-VL (7B)** | Visual classification + reasoning | HuggingFace Transformers |
| **SAM 2** | Tumor segmentation | segment-anything-2 |
| **ViT-B/16** | Image classification | torchvision (fine-tuned) |
| **Cox PH + RSF** | Survival analysis | lifelines + scikit-survival |

## Quick Start

### Prerequisites
- Python 3.11+
- Node.js 20+
- Docker & Docker Compose (for full-stack deployment)
- NVIDIA GPU recommended for inference (CPU fallback available)

### Option 1: Docker Compose (Recommended)

```bash
# Clone and configure
cp backend/.env.example backend/.env
# Edit backend/.env with your settings

# Launch full stack
docker compose up --build
```

Services:
- Frontend: http://localhost:3000
- Admin: http://localhost:3001
- API: http://localhost:8000
- API Docs: http://localhost:8000/docs
- MLflow: http://localhost:5000
- Grafana: http://localhost:3002
- Prometheus: http://localhost:9090

### Option 2: Local Development

```bash
# Setup
./scripts/setup.sh

# Backend
source venv/bin/activate
uvicorn backend.app.main:app --reload --port 8000

# Frontend (new terminal)
cd frontend && npm run dev

# Admin (new terminal)
cd admin && npm run dev
```

### Download Model Weights

```bash
./scripts/download_models.sh
```

Models that are not downloaded will use fallback modes (template reports, pretrained ViT, contour-based segmentation).

## Project Structure

```
BreastCancerAnalyzer/
├── backend/                    # FastAPI backend
│   ├── app/
│   │   ├── api/routes/         # API endpoints (auth, analysis, admin)
│   │   ├── core/               # Config, security
│   │   ├── db/                 # Database engine, sessions
│   │   ├── models/             # SQLAlchemy ORM models
│   │   ├── schemas/            # Pydantic request/response schemas
│   │   ├── services/
│   │   │   ├── ai/             # AI models (classifier, segmenter, survival, LLM)
│   │   │   └── mlops/          # Tracking, fine-tuning, monitoring
│   │   ├── main.py             # FastAPI app entry point
│   │   └── celery_app.py       # Celery worker
│   ├── tests/
│   └── requirements.txt
├── frontend/                   # React web/mobile app
│   └── src/
│       ├── screens/            # Home, Analyze, Survival, Results
│       └── services/           # API client
├── admin/                      # React admin dashboard
│   └── src/
│       ├── pages/              # Dashboard, Models, FineTune, Training, Experiments, Monitoring
│       └── services/           # API client
├── ml/                         # Training & evaluation scripts
│   ├── configs/                # YAML training configs
│   ├── training/               # Training scripts
│   └── evaluation/             # Evaluation scripts
├── models/weights/             # Model weight files (gitignored)
├── data/                       # Uploads and datasets (gitignored)
├── infra/                      # Docker, Prometheus, K8s configs
├── scripts/                    # Setup and utility scripts
└── docker-compose.yml          # Full-stack deployment
```

## API Endpoints

### Authentication
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/auth/register` | Register new user |
| POST | `/api/v1/auth/login` | Authenticate and get token |

### Analysis
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/analysis/patients` | Create patient case |
| GET | `/api/v1/analysis/patients` | List patient cases |
| POST | `/api/v1/analysis/classify` | Classify histopathology image |
| POST | `/api/v1/analysis/segment` | Segment tumor regions |
| POST | `/api/v1/analysis/survival` | Predict survival outcomes |
| POST | `/api/v1/analysis/report` | Generate AI medical report |
| GET | `/api/v1/analysis/results/{case_id}` | Get case results |

### Admin / MLOps
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/admin/dashboard` | MLOps dashboard stats |
| GET/POST | `/api/v1/admin/models` | Model registry CRUD |
| POST | `/api/v1/admin/models/{id}/activate` | Activate model version |
| GET/POST | `/api/v1/admin/training-jobs` | Training job management |
| POST | `/api/v1/admin/finetune` | Start LoRA fine-tuning |
| GET | `/api/v1/admin/experiments` | MLflow experiment history |
| GET | `/api/v1/admin/system/metrics` | System resource metrics |
| GET | `/api/v1/admin/system/health` | Model health status |

## Training

### Train Classifier
```bash
python -m ml.training.train_classifier \
  --data-dir data/datasets/histopathology \
  --epochs 30 \
  --batch-size 32 \
  --lr 1e-4
```

### Evaluate Model
```bash
python -m ml.evaluation.evaluate \
  --model models/weights/breast_cancer_classifier.pt \
  --data-dir data/datasets/histopathology/test
```

### Fine-Tune LLM (via API)
```bash
curl -X POST http://localhost:8000/api/v1/admin/finetune \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "base_model": "llama",
    "dataset_name": "medical_reports_dataset",
    "training_config": {
      "epochs": 3,
      "lora_rank": 16,
      "learning_rate": 2e-5
    }
  }'
```

## Monitoring

- **Prometheus** scrapes API metrics at `/metrics`
- **Grafana** dashboards for visualization (default: admin/admin)
- **MLflow** UI for experiment tracking and model comparison
- Admin dashboard provides real-time system metrics and model health

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | FastAPI, SQLAlchemy, Celery |
| Frontend | React 19, TailwindCSS, Recharts |
| AI/ML | PyTorch, Transformers, PEFT, lifelines |
| LLM | LLaMA (llama.cpp), Qwen (Transformers) |
| Segmentation | SAM2 (Segment Anything Model 2) |
| MLOps | MLflow, W&B, Optuna, Ray |
| Database | PostgreSQL, Redis |
| Monitoring | Prometheus, Grafana |
| Deployment | Docker Compose, Nginx |

## Disclaimer

This application is intended for **research and educational purposes only**. All AI-generated analyses, classifications, and survival predictions must be reviewed and confirmed by qualified healthcare professionals before any clinical decision-making.
