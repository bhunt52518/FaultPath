from enum import Enum




class EquipmentStatus(str, Enum):
    ACTIVE = "ACTIVE"
    INACTIVE = "INACTIVE"
    RETIRED = "RETIRED"

class AlarmSeverity(str, Enum):
    GENERAL = "GENERAL"
    WARNING = "WARNING"
    FAULT = "FAULT"

class FaultStatus(str, Enum):
    OPEN = "OPEN"
    RESOLVED = "RESOLVED"
    CLOSED = "CLOSED"

class DiagnosticSessionStatus(str, Enum):
    NOT_STARTED = "NOT_STARTED"
    INPROGRESS = "INPROGRESS"
    SUSPENDED = "SUSPENDED"
    COMPLETED = "COMPLETED"

class UserRole(str, Enum):
    TECHNICIAN = "TECHNICIAN"
    ADMIN = "ADMIN"
