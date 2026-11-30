class NotFoundError(Exception):
    """Raised by the service layer when a requested record does not exist.

    Services stay independent of HTTP; main.py maps this exception to a 404 response.
    """

    def __init__(self, resource: str, resource_id: int) -> None:
        self.resource = resource
        self.resource_id = resource_id
        super().__init__(f"{resource} with id {resource_id} not found")
