def calculate_signal_time(vehicle_count):

    if vehicle_count <= 5:
        return 15

    elif vehicle_count <= 15:
        return 30

    else:
        return 45