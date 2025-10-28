import numpy as np
import matplotlib.pyplot as plt

from user import User, UserStatus, UserArea
from station import BaseStation, SmallCell, StationType

#simulation time step size: deltaT = 1 second
#total simulation time : 1 or more hours
#mobile Rx Threshold: RSL_thresh = -102 dbm
#number of users: 800
#call rate: lambda = 1 call per hour
#average call duration: H = 3 mins per call (180s/call)


def process_idle_user(user: User, bstn: BaseStation, scell: SmallCell, 
                      delta_t: float) -> None:
    # 1.b If the user does not make a call request,
    # we are done:  go on to the next user
    if not user.make_call(delta_t):
        return
    
    # 1.c If the user DOES make a call request
    location = user.get_location()
    direction = user.get_direction()
    bstn_rsl = bstn.get_rsl(location)
    scell_rsl = scell.get_rsl(location)
    is_connected = False
    # 1.c.iv users outside convention centre
    if user.area == UserArea.ROAD or user.area == UserArea.PARKING:
        if bstn_rsl >= user.rsl_thresh:
            bstn.call_attempt_counter += 1
            if bstn.has_available_chennel():
                bstn.setup_call(user)
                is_connected = True
            else:
                bstn.block4capacity_counter += 1
        else:
            bstn.block4power_counter += 1
        if not is_connected:
            if scell_rsl >= user.rsl_thresh:
                scell.call_attempt_counter += 1
                if scell.has_available_chennel():
                    scell.setup_call(user)
                    is_connected = True
        if not is_connected:
            if bstn_rsl < user.rsl_thresh:
                bstn.drop4power_counter += 1
            else:
                bstn.drop4capacity_counter += 1
    # 1.c.vii users inside the convention centre
    elif user.area == UserArea.CONVENTION:
        if scell_rsl >= user.rsl_thresh:
            scell.call_attempt_counter += 1
            if scell.has_available_chennel():
                scell.setup_call(user)
                is_connected = True
            else:
                scell.block4capacity_counter += 1
        else:
            scell.block4power_counter += 1
        if not is_connected:
            if bstn_rsl >= user.rsl_thresh:
                bstn.call_attempt_counter += 1
                if bstn.has_available_chennel():
                    bstn.setup_call(user)
                    is_connected = True
        if not is_connected:
            if scell_rsl < user.rsl_thresh:
                scell.drop4power_counter += 1
            else:
                scell.drop4capacity_counter += 1

# 2.a for each users who does have a call up
def process_active_user(user: User, bstn: BaseStation, scell: SmallCell) -> None:
    # update user location
    location = user.update_location()
    ret = 0
    if user.serving_station == StationType.BASESTATION:
        ret = bstn.update_call(user, scell)
    if user.serving_station == StationType.SMALLCELL:
        ret = scell.update_call(user, bstn)
    if ret != 0:
        return
    # 2.d calculate RSL
    bstn_rsl = bstn.get_rsl(location)
    scell_rsl = scell.get_rsl(location)
    # 2.e call drop for bstn
    if user.serving_station == StationType.BASESTATION:
        if bstn_rsl < user.rsl_thresh:
            bstn.drop_call(user)
        else:
            if scell_rsl > bstn_rsl:
                bstn.attempt_handoff(user, scell)
    if user.serving_station == StationType.SMALLCELL:
        if scell_rsl < user.rsl_thresh:
            scell.drop_call(user)
        else:
            if bstn_rsl > scell_rsl:
                scell.attempt_handoff(user, bstn)


def collect_stat(bstn: BaseStation, scell: SmallCell, time_stamp: int):
    bstn.collect_stat(time_stamp)
    scell.collect_stat(time_stamp)

def simulate():
    # initialize properties, like number of users
    p_convention = 0.5
    p_parking = 0.2
    p_road = 0.3
    delta_t = 1
    t_total = 60 
    num_users = 3000

    # initialize all users
    users = []
    for i in range(int(num_users * p_convention)):
        user = User(area=UserArea.CONVENTION)
        users.append(user)
    for i in range(int(num_users * p_parking)):
        user = User(area=UserArea.PARKING)
        users.append(user)
    for i in range(int(num_users * p_road)):
        user = User(area=UserArea.ROAD)
        users.append(user)
    # initialize basestation and small cell
    bstn = BaseStation(height=50, eirp=62, num_channel=30, frequency=1900)
    scell = SmallCell(height=10, eirp=27, num_channel=30, frequency=3600)
    for t in range(0, t_total, delta_t):
        # 1. For each user that does not have a call up
        for user in users:
            # 1. For each user that does not have a call up
            if user.status is UserStatus.IDLE:
                process_idle_user(user, bstn, scell, delta_t)
            # 2. For each user who DOES have a call up
            if user.status is UserStatus.ACTIVE:
                process_active_user(user, bstn, scell)

        print(f"time: {t}")
        for user, call in bstn.calls.items():
            print(f'user: {user}, call left: {call.call_time_left}, serving: {call.serving_station}')
        # 3. Collect statistics and update information about the basestation and the small cell.
        if t == 3599 or t == 7199 or t == 10799 or t == 14399:
            collect_stat(bstn, scell, t)


if __name__ == "__main__":
    simulate()
