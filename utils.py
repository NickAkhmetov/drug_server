import numpy as np
from flask.json.provider import DefaultJSONProvider


class NumpyJSONProvider(DefaultJSONProvider):
    """JSON provider that handles numpy types."""

    @staticmethod
    def default(o):
        if isinstance(o, np.float32):
            return round(float(o), 3)
        return DefaultJSONProvider.default(o)
