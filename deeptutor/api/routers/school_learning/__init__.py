"""School access requires local authentication even on single-user hosts."""

from fastapi import APIRouter

from . import assignments, controls, family, insights, lessons, mastery, rewards, textbooks
from .dependencies import SchoolRoute

router = APIRouter(route_class=SchoolRoute)
# The lazy route index consumes flat, prefix-free module routes.
router.routes.extend(family.router.routes)
router.routes.extend(controls.router.routes)
router.routes.extend(textbooks.router.routes)
router.routes.extend(assignments.router.routes)
router.routes.extend(lessons.router.routes)
router.routes.extend(mastery.router.routes)
router.routes.extend(insights.router.routes)
router.routes.extend(rewards.router.routes)
