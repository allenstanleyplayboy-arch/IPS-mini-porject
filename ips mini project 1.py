
import tkinter as tk
from tkinter import ttk, messagebox


class CampusCrowdManager:

    def __init__(self, root):
        self.root = root
        self.root.title("Campus Bus Boarding & Crowd Management")
        self.root.geometry("900x700")
        self.root.configure(bg="#f3f6fb")

        self.student_var = tk.StringVar()
        self.capacity_var = tk.StringVar(value="100")
        self.vehicle_var = tk.StringVar(value="0")
        self.crossing_var = tk.BooleanVar()

        self.create_interface()

    def create_interface(self):

        # Header
        header = tk.Frame(
            self.root, bg="#17365d", pady=20
        )
        header.pack(fill="x")

        tk.Label(
            header,
            text="CAMPUS BUS BOARDING",
            font=("Arial", 22, "bold"),
            fg="white",
            bg="#17365d"
        ).pack()

        tk.Label(
            header,
            text="Pedestrian Crowd & Traffic Management System",
            font=("Arial", 11),
            fg="white",
            bg="#17365d"
        ).pack()

        # Main section
        main = tk.Frame(
            self.root, bg="#f3f6fb", padx=25, pady=20
        )
        main.pack(fill="both", expand=True)

        # Input section
        input_frame = tk.LabelFrame(
            main,
            text="Observation Details",
            font=("Arial", 12, "bold"),
            bg="white",
            padx=15,
            pady=15
        )
        input_frame.pack(fill="x")

        self.add_input(
            input_frame,
            "Estimated number of students:",
            self.student_var,
            0
        )

        self.add_input(
            input_frame,
            "Waiting area capacity:",
            self.capacity_var,
            1
        )

        self.add_input(
            input_frame,
            "Vehicles passing per minute:",
            self.vehicle_var,
            2
        )

        tk.Checkbutton(
            input_frame,
            text="Students are crossing the vehicle driveway",
            variable=self.crossing_var,
            bg="white",
            font=("Arial", 10)
        ).grid(row=3, column=0, columnspan=2, pady=10)

        # Buttons
        button_frame = tk.Frame(main, bg="#f3f6fb")
        button_frame.pack(pady=15)

        ttk.Button(
            button_frame,
            text="Assess Situation",
            command=self.assess
        ).pack(side="left", padx=5)

        ttk.Button(
            button_frame,
            text="Load Sample",
            command=self.load_sample
        ).pack(side="left", padx=5)

        ttk.Button(
            button_frame,
            text="Clear",
            command=self.clear
        ).pack(side="left", padx=5)

        # Result section
        result_frame = tk.LabelFrame(
            main,
            text="Assessment Dashboard",
            font=("Arial", 12, "bold"),
            bg="white",
            padx=15,
            pady=15
        )
        result_frame.pack(fill="both", expand=True)

        self.status_label = tk.Label(
            result_frame,
            text="Awaiting Observation Data",
            font=("Arial", 17, "bold"),
            fg="#53657d",
            bg="white"
        )
        self.status_label.pack(anchor="w", pady=10)

        self.result_label = tk.Label(
            result_frame,
            text="Enter observation details and click Assess Situation.",
            font=("Arial", 10),
            fg="#34445a",
            bg="white",
            justify="left"
        )
        self.result_label.pack(anchor="w", pady=10)

        # Progress bar
        tk.Label(
            result_frame,
            text="Waiting Area Occupancy",
            bg="white",
            font=("Arial", 10, "bold")
        ).pack(anchor="w")

        self.progress = ttk.Progressbar(
            result_frame,
            maximum=100,
            mode="determinate"
        )
        self.progress.pack(fill="x", pady=10)

        # Recommendations
        tk.Label(
            result_frame,
            text="Safety Recommendations",
            bg="white",
            font=("Arial", 11, "bold")
        ).pack(anchor="w", pady=5)

        self.recommendations = tk.Text(
            result_frame,
            height=7,
            font=("Arial", 10),
            wrap="word",
            bg="#f7f9fc"
        )
        self.recommendations.pack(fill="both", expand=True)

        self.recommendations.insert(
            "1.0",
            "Recommendations will appear here."
        )
        self.recommendations.config(state="disabled")

    def add_input(self, parent, label, variable, row):

        tk.Label(
            parent,
            text=label,
            font=("Arial", 10),
            bg="white"
        ).grid(row=row, column=0, sticky="w", pady=8)

        ttk.Entry(
            parent,
            textvariable=variable,
            width=20
        ).grid(row=row, column=1, sticky="w", pady=8)

    def get_number(self, value, name, allow_blank=False):

        value = value.strip()

        if allow_blank and value == "":
            return None

        try:
            number = float(value)

            if number < 0 or not number.is_integer():
                raise ValueError

            return int(number)

        except ValueError:
            raise ValueError(
                name + " must be a non-negative whole number."
            )

    def assess(self):

        try:
            students = self.get_number(
                self.student_var.get(),
                "Student count",
                allow_blank=True
            )

            capacity = self.get_number(
                self.capacity_var.get(),
                "Waiting area capacity"
            )

            vehicles = self.get_number(
                self.vehicle_var.get(),
                "Vehicle count"
            )

            if capacity == 0:
                raise ValueError(
                    "Waiting area capacity must be greater than zero."
                )

        except ValueError as error:
            messagebox.showerror("Invalid Input", str(error))
            return

        crossing = self.crossing_var.get()

        recommendations = []
        alerts = []

        if students is None:

            occupancy = None
            crowd_level = "UNKNOWN"

            recommendations.append(
                "Student count is unknown. Observe or estimate "
                "the number of waiting students."
            )

            self.progress["value"] = 0

        else:

            occupancy = (students / capacity) * 100

            self.progress["value"] = min(occupancy, 100)

            if occupancy < 50:

                crowd_level = "LOW CROWDING"

                recommendations.append(
                    "Continue monitoring the waiting area."
                )

                recommendations.append(
                    "Keep the pedestrian pathway clear."
                )

            elif occupancy <= 80:

                crowd_level = "MODERATE CROWDING"

                recommendations.append(
                    "Organize students into orderly boarding groups."
                )

                recommendations.append(
                    "Prevent students from spreading into the vehicle lane."
                )

            else:

                crowd_level = "HIGH CROWDING"

                alerts.append(
                    "Waiting area occupancy is above 80%."
                )

                recommendations.append(
                    "Control additional gathering in the crowded waiting area."
                )

                recommendations.append(
                    "Organize boarding in smaller groups."
                )

        # Check pedestrian and vehicle interaction

        if crossing and vehicles > 0:

            alerts.append(
                "Students are crossing while vehicles are passing."
            )

            recommendations.append(
                "Arrange supervised pedestrian crossing."
            )

            recommendations.append(
                "Coordinate vehicle movement to avoid pedestrian conflicts."
            )

        elif crossing:

            recommendations.append(
                "Ensure vehicles are stopped before students cross."
            )

        elif vehicles > 0:

            recommendations.append(
                "Keep students away from the vehicle driveway."
            )

        if vehicles == 0:

            recommendations.append(
                "Continue monitoring vehicle movement during boarding."
            )

        # Determine final status

        if alerts:

            status = "ATTENTION REQUIRED"
            color = "#b42318"

        elif students is None:

            status = "OBSERVATION INCOMPLETE"
            color = "#946200"

        elif crowd_level == "HIGH CROWDING":

            status = "HIGH CROWDING"
            color = "#b42318"

        elif crowd_level == "MODERATE CROWDING":

            status = "MODERATE CROWDING"
            color = "#946200"

        else:

            status = "LOW CROWDING"
            color = "#18794e"

        self.status_label.config(
            text=status,
            fg=color
        )

        # Display results

        student_text = (
            "Unknown" if students is None else str(students)
        )

        result = (
            f"Estimated students waiting: {student_text}\n"
            f"Waiting area capacity: {capacity}\n"
            f"Vehicles passing per minute: {vehicles}\n"
            f"Students crossing driveway: "
            f"{'Yes' if crossing else 'No'}\n"
            f"Crowd assessment: {crowd_level}"
        )

        if occupancy is not None:
            result += f"\nOccupancy percentage: {occupancy:.1f}%"

        if alerts:
            result += "\n\nALERTS:\n"
            result += "\n".join(
                "- " + alert for alert in alerts
            )

        self.result_label.config(text=result)

        # Display recommendations

        self.recommendations.config(state="normal")
        self.recommendations.delete("1.0", "end")

        for item in recommendations:
            self.recommendations.insert(
                "end", "• " + item + "\n\n"
            )

        self.recommendations.config(state="disabled")

    def load_sample(self):

        self.student_var.set("90")
        self.capacity_var.set("100")
        self.vehicle_var.set("6")
        self.crossing_var.set(True)

        self.assess()

    def clear(self):

        self.student_var.set("")
        self.capacity_var.set("100")
        self.vehicle_var.set("0")
        self.crossing_var.set(False)

        self.status_label.config(
            text="Awaiting Observation Data",
            fg="#53657d"
        )

        self.result_label.config(
            text="Enter observation details and click Assess Situation."
        )

        self.progress["value"] = 0

        self.recommendations.config(state="normal")
        self.recommendations.delete("1.0", "end")
        self.recommendations.insert(
            "1.0",
            "Recommendations will appear here."
        )
        self.recommendations.config(state="disabled")


# Main program

if __name__ == "__main__":

    root = tk.Tk()

    app = CampusCrowdManager(root)

    root.mainloop()
