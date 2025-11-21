import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from pymeasure.instruments.keithley import Keithley2000
from scipy.interpolate import UnivariateSpline

from pymeasure.instruments.hp import HP4145x


class VoltageCompensator:
    def __init__(self, df):
        """
        Initializes the compensator with Univariate Spline models for different voltage ranges.
        :param df: Pandas DataFrame containing 'set_voltage' and measured errors.
        """
        self.splines = {"keithley_smu1": {}, "keithley_smu2": {}, "keithley_smu3": {}, "keithley_smu4": {}}
        self.voltage_ranges = [(0, 7.6, 0.0000001), (7.6001, 20, 0.000003), (20.001, 40, 0.00004),
                               (40.001, 100, 0.0008)]
        self.fit(df)

    def fit(self, df):
        """
        Fits separate compensation models for different voltage ranges and SMUs.
        :param df: Pandas DataFrame containing 'set_voltage' and error columns for each SMU.
        """
        for smu in self.splines.keys():
            for v_min, v_max, smoothing in self.voltage_ranges:
                df_range = df[(df["set_voltage"] >= v_min) & (df["set_voltage"] < v_max)]
                if not df_range.empty:
                    X = df_range["set_voltage"].values
                    y = df_range[smu].values  # Now error is precomputed in the dataframe
                    self.splines[smu][(v_min, v_max)] = UnivariateSpline(X, y, s=smoothing)

    def compensate(self, measured_voltage, smu):
        """
        Applies the appropriate compensation model based on the voltage range and SMU.
        :param measured_voltage: Voltage to be corrected.
        :param smu: The specific SMU column to use.
        :return: Compensated voltage.
        """
        for (v_min, v_max), spline in self.splines[smu].items():
            if v_min <= measured_voltage < v_max:
                error_estimate = spline(measured_voltage)
                return measured_voltage - error_estimate
        return measured_voltage  # Return unmodified if outside defined ranges

    def diagnose(self, df, smu):
        """
        Plots the original error data and the model's fitted curves for different voltage ranges for a specific SMU.
        :param df: Pandas DataFrame containing 'set_voltage' and error columns for each SMU.
        :param smu: The specific SMU column to diagnose.
        """
        plt.figure(figsize=(8, 6))

        for (v_min, v_max), spline in self.splines[smu].items():
            df_range = df[(df["set_voltage"] >= v_min) & (df["set_voltage"] < v_max)]
            X = df_range["set_voltage"].values
            y = df_range[smu].values
            X_fit = np.linspace(X.min(), X.max(), 100)
            y_fit = spline(X_fit)
            plt.scatter(X, y, label=f'Measured Error {v_min}-{v_max}V', alpha=0.6)
            plt.plot(X_fit, y_fit, label=f'Fitted Spline {v_min}-{v_max}V')

        plt.xlabel('Set Voltage')
        plt.ylabel('Error')
        plt.title(f'Voltage Error Diagnosis for {smu}')
        plt.legend()
        plt.grid(True)
        plt.show()


def voltage_error_plot():
    instr = Keithley2000("TCPIP0::192.168.178.39::1394::SOCKET", write_termination="\n", read_termination='\n',
                         timeout=4000)
    instr.mode = 'voltage'
    instr.ask("*IDN?")

    hp4145a = HP4145x("GPIB::17")
    hp4145a.clear()
    hp4145a.write("IT1")
    hp4145a.mode = "USER_MODE"
    # print(float(instr.voltage[0][0:-3]))

    data = {'set_voltage': []}

    import time

    for smu in [hp4145a.SMU1, hp4145a.SMU2, hp4145a.SMU3, hp4145a.SMU4]:
        print(f"Change SMU connection to {smu} and press Enter")
        input()
        smu.current_compliance = 10e-3
        # data[f"smu{smu.id}"] = []
        data[f"keithley_smu{smu.id}"] = []
        rane = np.arange(0, 100, 0.1)
        data['set_voltage'] = list(rane)
        for set_voltage in tqdm.tqdm(rane):
            smu.voltage = set_voltage
            # data[f"smu{smu.id}"].append(set_voltage - smu.voltage)
            data[f"keithley_smu{smu.id}"].append(set_voltage - float(instr.voltage[0][0:-3]))

    df = pd.DataFrame(data)  # , index=list(range(len(data['set_voltage']))))
    df.to_csv("measured_data.csv")
    df.plot()
    # print("Line graph: ")
    print(df)
    # plt.plot(df["set_voltage"].values, df["smu_voltage"].values, df["keithley_voltage"].values)
    plt.show()

# Example usage:
df = pd.read_csv("measured_data.csv")  # Load data from CSV, where error is precomputed
compensator = VoltageCompensator(df)
corrected_voltage = compensator.compensate(21, "keithley_smu1")
compensator.diagnose(df, "keithley_smu1")
