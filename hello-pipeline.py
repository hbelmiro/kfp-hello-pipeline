from kfp import dsl


@dsl.component(
    base_image="registry.access.redhat.com/ubi10/python-314-minimal@sha256:2cbf5dc78289094e982ed9acd10cf1739bc09681816843246d2e04a43a9328e8"
)
def comp(message: str) -> str:
    print(message)
    return message


@dsl.pipeline
def my_pipeline(message: str) -> str:
    return comp(message=message).output
