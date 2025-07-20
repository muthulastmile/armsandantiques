from rest_framework import pagination
from rest_framework.response import Response


class LimitOffsetHeaderPagination(pagination.LimitOffsetPagination):
    default_limit = 15

    def get_paginated_response(self, data):
        return Response(data, headers={
            'X-Pagination-Total': self.count,
            'X-Pagination-Next': self.get_next_link() or 'null',
            'X-Pagination-Prev': self.get_previous_link() or 'null',
        })
