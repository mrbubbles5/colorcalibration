compilePythonBin:
	if [ -d "./out" ]; then\
    		rm -r out;\
	fi
	mkdir out
	cp -r src/ out/
	python3 -m compileall -b -f -o 2 ./out/
	rm ./out/src/*.py

createEnvironment:
	if conda env list | grep -q "^colorcalibration\s"; then\
	    echo "Environment 'colorcalibration' already exists.";\
	else\
	    echo "Creating environment colorcalibration.";\
	    conda create -y -n colorcalibration python=3.9;\
	fi

loadPackage:
	if conda list | grep -q "^opencv\s"; then\
	    echo "cv2 (OpenCV) is already installed in colorcalibration.";\
	else\
	    echo "Installing cv2 (OpenCV) in colorcalibration.";\
	    conda install -y -n colorcalibration -c conda-forge opencv=4.10;\
	fi
	echo "Environment colorcalibration is ready with cv2 installed."

run:
	#make compilePythonBin    
#python3 out/src/startup.pyc
	#source ~miniconda3/bin/activate/
	make createEnvironment
	conda run -n colorcalibration --no-capture-output make loadPackage
	conda run -n colorcalibration --no-capture-output python src/Main.py
	
evaluate:
	make createEnvironment
	conda run -n colorcalibration --no-capture-output make loadPackage
	conda run -n colorcalibration --no-capture-output python src/Evaluation.py

compile:
	pyinstaller --onefile src/startup.py


