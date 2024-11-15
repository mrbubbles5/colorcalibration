compilePythonBin:
	if [ -d "./out" ]; then\
    	rm -r out;\
    fi
	mkdir out
	cp -r src/ out/
	python3 -m compileall -b -f -o 2 ./out/
	rm ./out/src/*.py

run:
	make compilePythonBin
	python3 out/src/startup.pyc

compile:
	pyinstaller --onefile src/startup.py


