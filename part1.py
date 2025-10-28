import numpy as np
import matplotlib.pyplot as plt

# from bstn: cost231 loss
def bstn_cost231_loss(d):
    f_bstn = 1900
    h_bstn = 50
    h_mobile = 1.7
    a_hm = (1.1*np.log10(f_bstn) - 0.7)*h_mobile - (1.56*np.log10(f_bstn)-0.8)
    if d == 0:
        pl_50 = 0
    else:
        pl_50 = 46.3 + 33.9*np.log10(f_bstn) - 13.82*np.log10(h_bstn) + (44.9-6.55*np.log10(h_bstn))*np.log10(d/1000) - a_hm
    return pl_50

# rsl from bstn use cost231
def rsl_bstn_cost231(d):
    eirp_bstn = 62
    rsl_bstn_cost231 = eirp_bstn - bstn_cost231_loss(d)
    return rsl_bstn_cost231

#fsl from small cell
def scell_fsl(d):
    f_scell = 3600
    if d == 0:
        scell_fsl = 0
    else:
        scell_fsl = 20 * np.log10(d/1000) + 20 * np.log10(f_scell) + 32.45
    return scell_fsl    

#rsl from small cell use FSL
def rsl_scell_fsl(d):
    eirp_scell = 27
    rsl = eirp_scell - scell_fsl(d)
    return rsl

def first_graph():
    distance_bstn = np.arange(0, 2001)
    distance_scell = 2000 - distance_bstn

    y = [rsl_bstn_cost231(d) for d in distance_bstn]
    z = [rsl_scell_fsl(d) for d in distance_scell]

    plt.plot(distance_bstn, y, color = 'red')
    plt.plot(distance_bstn, z, color = 'blue')
    plt.xlabel("distance")
    plt.ylabel("rsl")
    plt.title("first graph(distance starting from west-end of road)")
    plt.grid(axis = 'x', linestyle = '--')
    plt.grid(axis = 'y', linestyle = '--')
    plt.legend(['RSL from the basestation','RSL from the small cell '], loc="upper right")
    plt.show()

# rsl from bstn use cost231 and penetration
def rsl_penetration_bstn(d_bstn):
    if d_bstn >= 0 and d_bstn <= 1800:
        penetration_loss = 0
        rsl = rsl_bstn_cost231(d_bstn) - penetration_loss
    elif d_bstn > 1800 and d_bstn <= 1810:
        penetration_loss = (d_bstn - 1800)/10 * 21
        rsl = rsl_bstn_cost231(d_bstn) - penetration_loss
    elif d_bstn > 1810 and d_bstn <= 2000:
        penetration_loss = 21
        rsl = rsl_bstn_cost231(d_bstn) - penetration_loss
    return rsl

#rsl from small cell use FSL and penetration
def rsl_penetration_scell(d_scell):
    if d_scell >= 0 and d_scell <= 190:
        penetration_loss = 0
        rsl = rsl_scell_fsl(d_scell) - penetration_loss
    elif d_scell > 190 and d_scell <= 200:
        penetration_loss = (d_scell - 190)/10 * 44
        rsl = rsl_scell_fsl(d_scell) - penetration_loss
    elif d_scell > 200 and d_scell <= 2000:
        penetration_loss = 44
        rsl = rsl_scell_fsl(d_scell) - penetration_loss
    return rsl

def second_graph():
    distance_bstn = np.arange(0, 2001)
    distance_scell = 2000 - distance_bstn

    y = [rsl_penetration_bstn(d_bstn) for d_bstn in distance_bstn]
    z = [rsl_penetration_scell(d_scell) for d_scell in distance_scell]

    plt.plot(distance_bstn, y, color = 'red')
    plt.plot(distance_bstn, z, color = 'blue')
    plt.xlabel("distance")
    plt.ylabel("rsl")
    plt.title("second graph(distance starting from west-end of road)")
    plt.grid(axis = 'x', linestyle = '--')
    plt.grid(axis = 'y', linestyle = '--')
    plt.legend(['RSL from the basestation','RSL from the small cell '], loc="upper right")
    plt.show()

shadowing_losses = None

# shadowing loss from bstn
def compute_shadowing_loss(section_lenth = 10, mean_db = 0, std_db = 2):
    shadowing_losses = []
    for d in range(0, 2001):
        if d % section_lenth == 0:
            if d < 1800:
                shadowing_losses.append(np.random.normal(mean_db, std_db))
            else:
                shadowing_losses.append(shadowing_losses[180])
        else:
            shadowing_losses.append(shadowing_losses[d - d % section_lenth])
    return shadowing_losses

# give the same value of shadowing all the time
def shadowing_loss(d, section_lenth = 10, mean_db = 0, std_db = 2):
    global shadowing_losses
    if shadowing_losses is None:
        shadowing_losses = compute_shadowing_loss(section_lenth, mean_db, std_db)
    return shadowing_losses[d]

# fading loss
def fading_loss():
    real_part = np.random.normal(0, 1, 10)
    imaginary_part = np.random.normal(0, 1, 10)
    complex_gaussian = real_part + 1j * imaginary_part
    rayleigh_samples = np.abs(complex_gaussian)
    liner_value = rayleigh_samples ** 2
    value_db = 10 * np.log10(liner_value)
    fading_loss = np.sort(value_db)[1]
    # print("fading loss", fading_loss)
    return fading_loss

def rsl_final_bstn(d_bstn):
    rsl_final_bstn = rsl_penetration_bstn(d_bstn) - shadowing_loss(d_bstn) + fading_loss()
    return rsl_final_bstn

def rsl_final_scell(d_scell):
    rsl_final_scell = rsl_penetration_scell(d_scell) + fading_loss()
    return rsl_final_scell

def third_graph():
    distance_bstn = np.arange(0, 2001)
    distance_scell = 2000 - distance_bstn

    y = [rsl_final_bstn(d_bstn) for d_bstn in distance_bstn]
    z = [rsl_final_scell(d_scell) for d_scell in distance_scell]
    
    plt.plot(distance_bstn, y, color = 'red')
    plt.plot(distance_bstn, z, color = 'blue')
    plt.xlabel("distance")
    plt.ylabel("rsl")
    plt.title("thrid graph(distance starting from west-end of road)")
    plt.grid(axis = 'x', linestyle = '--')
    plt.grid(axis = 'y', linestyle = '--')
    plt.legend(['RSL from the basestation','RSL from the small cell '], loc="upper right")
    plt.show()

if __name__ == "__main__":
    first_graph()
    second_graph()
    third_graph()