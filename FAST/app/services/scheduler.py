from apscheduler.schedulers.background import BackgroundScheduler
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.models.loans import Loan

def accrue_loan_interest():
    """Logic to run every midnight"""
    db = SessionLocal()
    try:
        # Fetch all active loans
        active_loans = db.query(Loan).filter(Loan.status == "ACTIVE").all()
        for loan in active_loans:
            # Apply your interest calculation logic here
            # loan.balance += (loan.balance * (loan.interest_rate / 365))
            pass
        db.commit()
    except Exception as e:
        print(f"Error in interest accrual: {e}")
    finally:
        db.close()

def start_scheduler():
    scheduler = BackgroundScheduler()
    # Schedule to run at midnight every day
    scheduler.add_job(accrue_loan_interest, 'cron', hour=0, minute=0)
    scheduler.start()