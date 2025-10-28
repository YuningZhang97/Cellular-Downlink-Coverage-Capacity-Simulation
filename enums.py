from enum import Enum

class StationType(Enum):
    BASESTATION = 1
    SMALLCELL = 2


class UserStatus(Enum):
    IDLE = 1
    ACTIVE = 2


class UserArea(Enum):
    ROAD = 1
    PARKING = 2
    ENTRY = 3
    CONVENTION = 4

class UserDirection(Enum):
    EAST = 1
    WEST = 2
