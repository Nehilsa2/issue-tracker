from fastapi import FastAPI
# from app.routers import issue, comment, label, report

app = FastAPI(title="Issue Tracker API")

# app.include_router(issue.router, prefix="/issues", tags=["Issues"])
# app.include_router(comment.router, tags=["Comments"])
# app.include_router(label.router, tags=["Labels"])
# app.include_router(report.router, tags=["Reports"])

@app.get("/")
def health_check():
    return {"status": "ok"}
