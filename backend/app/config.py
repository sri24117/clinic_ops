from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
DB_PATH = ROOT / "backend" / "jyutrix_demo.db"
FRONTEND = ROOT / "frontend"


PLAN_PRICING = {
    "Starter": {"mrr": 2999, "setup_fee": 4999},
    "Growth": {"mrr": 5999, "setup_fee": 9999},
    "Pro": {"mrr": 9999, "setup_fee": 14999},
    "Trial": {"mrr": 0, "setup_fee": 0},
    "Founding": {"mrr": 2999, "setup_fee": 4999},
}
