from invoke import task


@task
def run(context):
    """Inicia o servidor FastAPI"""

    context.run("uvicorn app.main:app --reload")
