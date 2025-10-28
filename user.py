import numpy as np

from enums import UserArea, UserDirection, UserStatus, StationType

class User():
    status: UserStatus
    area: UserArea
    height: float
    rsl_thresh: float

    # initialize user
    def __init__(self, area: UserArea) -> None:
        self.height = 1.7
        self.rsl_thresh = -102
        self._lambda = 1 / (60 * 60)
        self.v_convention = 1
        self.v_parking = 1
        self.v_road = 15

        self.status = UserStatus.IDLE
        self.area = area
        self.location = 0.0
        self.direction = UserDirection.EAST

        self.serving_station = None

    # 1.a Determine if the user makes a call request. 
    # Each user without an active call will have a 
    # probability = λ*ΔT of making a call during that time step 
    def make_call(self, delta_t: float) -> bool:
        p = self._lambda * delta_t
        rand = np.random.rand()
        if rand < p:
            return True
        return False

    # 1.c.i Determin the user's location
    def get_location(self) -> int:
        if self.area == UserArea.ROAD:
            self.location = int(1 + np.random.rand() * 1699)
        elif self.area == UserArea.PARKING:
            self.location = int(1700 + np.random.rand() * 100)
        elif self.area == UserArea.CONVENTION:
            self.location = int(1800 + np.random.rand() * 199)
        return self.location


    # 1.c.ii Determin the user's location
    def get_direction(self) -> UserDirection:
        if self.area == UserArea.ROAD or self.area == UserArea.PARKING:
            self.direction = UserDirection.EAST
        elif self.area == UserArea.CONVENTION:
            self.direction = UserDirection.WEST
        return self.direction
    
    def update_location(self) -> int:
        if self.get_direction() == UserDirection.EAST:
            if self.location < 1700:
                self.location += self.v_road
            elif self.location >= 1700 and self.location < 1800:
                self.location += self.v_parking
            elif self.location >= 1800:
                self.location += self.v_convention
        elif self.get_direction() == UserDirection.WEST:
            if self.location < 1700:
                self.location -= self.v_road
            elif self.location >= 1700 and self.location < 1800:
                self.location -= self.v_parking
            elif self.location >= 1800:
                self.location -= self.v_convention
        return self.location

    def update_serving_station(self, serving_station: StationType) -> None:
        self.serving_station = serving_station

    