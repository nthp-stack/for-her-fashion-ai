"""CRM Lite – hồ sơ thử nghiệm nội bộ AI Service, Task 13.6."""
from .models import ConfirmedUpdate, Identity, Preferences, Profile
from .service import CRMService
from .storage import IdentityConflict, StorageError

__all__ = ["CRMService", "ConfirmedUpdate", "Identity", "IdentityConflict", "Preferences",
           "Profile", "StorageError"]
