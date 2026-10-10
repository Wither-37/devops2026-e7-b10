CC = cc
CFLAGS = -O0 -DMODE=7

app: main.o
	$(CC) main.o -o app

main.o: main.c config.h
	$(CC) $(CFLAGS) -c main.c -o main.o

.PHONY: clean
clean:
	rm -f main.o app
