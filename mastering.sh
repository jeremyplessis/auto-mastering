#!/bin/sh
sox 10_session.wav final.wav compand 0,0.05 -60,-60,-6,-6,0,-6 gain -n -0.5 dither -s
