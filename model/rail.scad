include <parameters.scad>

linear_extrude(height = length, convexity = 4)
    polygon(points = section);
