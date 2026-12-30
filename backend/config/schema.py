from drf_spectacular.openapi import AutoSchema


class GrowupAutoSchema(AutoSchema):
    def get_tags(self):
        path = self.path
        if path.startswith("/api/auth/") or path in ("/api/me/", "/api/me/education/"):
            return ["Authentication"]
        if path.startswith("/api/universities/") or path.startswith("/api/me/university/"):
            return ["Institutions"]
        if path.startswith("/api/scholarships/"):
            return ["Scholarship"]
        if (
            path.startswith("/api/courses/")
            or path.startswith("/api/teacher/courses/")
            or path.startswith("/api/me/enrollments/")
        ):
            return ["Courses"]
        return super().get_tags()
