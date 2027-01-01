import math

def calculate_circle_area(radius):
    if radius < 0:
        raise ValueError("Radius cannot be negative.")
    return math.pi * (radius ** 2)

if __name__ == "__main__":
    radius = 5.0
    area = calculate_circle_area(radius)
    print(f"The area of the circle with radius {radius} is {area:.2f}")
