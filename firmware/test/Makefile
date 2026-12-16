test: test_gesture
	./test_gesture

test_gesture: test_gesture.cpp ../satzball-remote/gesture.cpp ../satzball-remote/gesture.h
	$(CXX) -std=c++11 -Wall -Wextra -O1 -o $@ test_gesture.cpp ../satzball-remote/gesture.cpp

clean:
	rm -f test_gesture
.PHONY: test clean
