CC = cc
CFLAGS = -O0

hello: main.o
	$(CC) main.o -o hello

main.o: main.c
	$(CC) $(CFLAGS) -c main.c -o main.o

.PHONY: clean
clean:
	rm -f main.o hello
