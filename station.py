import numpy as np

from part1 import rsl_final_bstn, rsl_final_scell
from user import User
from enums import StationType, UserStatus

class Call():
    def __init__(self, serving_station: StationType, call_duration: float) -> None:
        self.serving_station = serving_station
        self.call_time_left = call_duration

class Station():
    def __init__(self, height: int, eirp: int, num_channel: int, frequency: int) -> None:
        # basic information
        self.height = height
        self.eirp = eirp
        self.num_channel = num_channel
        self.used_channel = 0
        self.frequency = frequency
        self.call_duration = 180.0

        # active call table (user_index -> call)
        self.calls = {}

        # stat information
        self.call_attempt_counter = 0
        self.success_call_connect_counter = 0
        self.success_call_complete_counter = 0
        self.block4capacity_counter = 0
        self.block4power_counter = 0
        self.drop4capacity_counter = 0
        self.drop4power_counter = 0
        self.attempt_handoff_counter = 0
        self.success_handoff_counter = 0
        self.fail_handoff_counter = 0
        self.attempt_handoff_locations = []

    def get_rsl(self, user_location: float) -> float:
        pass

    def has_available_chennel(self) -> bool:
        if self.used_channel < self.num_channel:
            return True
        return False

    def increment_block_counter(self) -> None:
        self.block_counter += 1

    def setup_call(self, user: User) -> None:
        pass

    def update_call(self, user: User, dest_station) -> None:
        self.calls[user].call_time_left -= 1
        self.calls[user].user_location = user.location
        if self.calls[user].call_time_left <= 0:
            self.calls.pop(user)
            self.used_channel -= 1
            self.success_call_complete_counter += 1
        if self.calls[user].user_location <= 1:
            self.calls.pop(user)
            self.used_channel -= 1
        if self.calls[user].user_location >= 1999:
            self.calls.pop(user)
            self.used_channel -= 1

    def drop_call(self, user: User) -> None:
        self.drop4power_counter += 1
        self.calls.pop(user)
        self.used_channel -= 1
        user.status = UserStatus.IDLE

    def attempt_handoff(self, user: User, dest_station) -> None:
        pass

    def collect_stat(self) -> None:
        print(f"\tthe number of channels currently in use: {self.used_channel}")
        print(f"\tthe number of call attempts: {self.call_attempt_counter}")
        print(f"\tthe number of successful call connections: {self.success_call_connect_counter}")
        print(f"\tthe number of successfully completed calls: {self.success_call_complete_counter}")
        print(f"\tthe number of handoff attempts: {self.attempt_handoff_counter}")
        print(f"\tthe number of successful handoffs: {self.success_handoff_counter}")
        print(f"\tthe number of handoff failures: {self.fail_handoff_counter}")
        print(f"\tthe number of call drops for capacity: {self.drop4capacity_counter}")
        print(f"\tthe number of drops for signal strength: {self.drop4power_counter}")
        print(f"\tthe number of blocks due to capacity: {self.block4capacity_counter}")
        print(f"\tthe number of blocks due to signal strength: {self.block4power_counter}")
        print(f"\tthe locations of attempted handoffs: {self.attempt_handoff_locations}")


class BaseStation(Station):
    def BaseStation(self, height: int, eirp: int, num_channel: int, frequency: int) -> None:
        super(Station, self).__init__(height, eirp, num_channel, frequency)

    def get_rsl(self, user_location: int) -> float:
        return rsl_final_bstn(user_location)
    
    def setup_call(self, user: User) -> None:
        call_duration = np.random.exponential(self.call_duration)
        call = Call(StationType.BASESTATION, call_duration)
        self.calls[user] = call
        self.used_channel += 1
        user.serving_station = StationType.BASESTATION
        user.status = UserStatus.ACTIVE
        self.success_call_connect_counter += 1

    def collect_stat(self, time_stamp: int) -> None:
        print(f"Time {time_stamp}, statistic for basestation:")
        Station.collect_stat(self)

    def update_call(self, user: User, other_station: Station) -> int:
        self.calls[user].call_time_left -= 1
        self.calls[user].user_location = user.location
        if self.calls[user].call_time_left <= 0:
            self.calls.pop(user)
            self.used_channel -= 1
            user.status = UserStatus.IDLE
            self.success_call_complete_counter += 1
            return -1
        elif self.calls[user].user_location <= 1:
            self.calls.pop(user)
            self.used_channel -= 1
            user.status = UserStatus.IDLE
            self.success_call_complete_counter += 1
            return -1
        elif self.calls[user].user_location >= 1999:
            self.calls.pop(user)
            self.used_channel -= 1
            user.status = UserStatus.IDLE
            other_station.success_call_complete_counter += 1
            return -1
        return 0

    def attempt_handoff(self, user: User, dest_station: Station) -> None:
        self.attempt_handoff_counter += 1
        self.attempt_handoff_locations.append(user.location)
        if dest_station.has_available_chennel():
            call = self.calls.pop(user)
            self.used_channel -= 1
            dest_station.calls[user] = call
            dest_station.used_channel += 1
            user.serving_station = StationType.SMALLCELL
            self.success_handoff_counter += 1
        else:
            self.fail_handoff_counter += 1
            dest_station.block4capacity_counter += 1
    
class SmallCell(Station):
    def SmallCell(self, height: int, eirp: int, num_channel: int, frequency: int) -> None:
        super(Station, self).__init__(height, eirp, num_channel, frequency)

    def get_rsl(self, user_location: int) -> float:
        return rsl_final_scell(2000 - user_location)
    
    def setup_call(self, user: User) -> None:
        call_duration = np.random.exponential(self.call_duration)
        call = Call(StationType.SMALLCELL, call_duration)
        self.calls[user] = call
        self.used_channel += 1
        user.serving_station = StationType.SMALLCELL
        user.status = UserStatus.ACTIVE
        self.success_call_connect_counter += 1
    
    def collect_stat(self, time_stamp: int) -> None:
        print(f"Time {time_stamp}, statistic for small cell:")
        Station.collect_stat(self)

    def update_call(self, user: User, other_station: Station) -> int:
        self.calls[user].call_time_left -= 1
        self.calls[user].user_location = user.location
        if self.calls[user].call_time_left <= 0:
            self.calls.pop(user)
            self.used_channel -= 1
            user.status = UserStatus.IDLE
            self.success_call_complete_counter += 1
            return -1
        elif self.calls[user].user_location <= 1:
            self.calls.pop(user)
            self.used_channel -= 1
            user.status = UserStatus.IDLE
            other_station.success_call_complete_counter += 1
            return -1
        elif self.calls[user].user_location >= 1999:
            self.calls.pop(user)
            self.used_channel -= 1
            user.status = UserStatus.IDLE
            self.success_call_complete_counter += 1
            return -1
        return 0

    def attempt_handoff(self, user: User, dest_station: Station) -> None:
        self.attempt_handoff_counter += 1
        self.attempt_handoff_locations.append(user.location)
        if dest_station.has_available_chennel():
            call = self.calls.pop(user)
            self.used_channel -= 1
            dest_station.calls[user] = call
            dest_station.used_channel += 1
            user.serving_station = StationType.BASESTATION
            self.success_handoff_counter += 1
        else:
            self.fail_handoff_counter += 1
            dest_station.block4capacity_counter += 1