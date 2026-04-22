class Task:
    def __init__(
        self,
        id,
        title,
        description,
        completed_at=None,
        deleted_at=None,
        updated_at=None,
    ) -> None:
        self.id = id
        self.title = title
        self.description = description
        self.completed_at = completed_at
        self.deleted_at = deleted_at
        self.updated_at = updated_at

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'deleted_at': self.deleted_at,
            'udpated_at': self.updated_at,
        }
