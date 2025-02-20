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
	if conda list | grep -q "^matplotlib\s"; then\
	    echo "matplotlib (matplotlib) is already installed in colorcalibration.";\
	else\
	    echo "Installing matplotlib (matplotlib) in colorcalibration.";\
	    conda install -y -n colorcalibration -c conda-forge matplotlib;\
	fi
	echo "Environment colorcalibration is ready with matplotlib installed."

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

testing:
	make createEnvironment
	conda run -n colorcalibration --no-capture-output make loadPackage
	#make sigmaSpace
	#make sigmaColor
	#make blockSize
	make tConstant

sigmaSpace:
#Testing of sigmaSpace
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultSigmaSpace10" -C 10
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultSigmaSpace30" -C 30
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultSigmaSpace50" -C 50
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultSigmaSpace70" -C 70
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultSigmaSpace100" -C 100
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultSigmaSpace120" -C 120
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultSigmaSpace140" -C 140
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultSigmaSpace160" -C 160
sigmaColor:
#Testing of sigmaColor
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultSigmaColor10" -C 10
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultSigmaColor30" -C 30
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultSigmaColor50" -C 50
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultSigmaColor70" -C 70
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultSigmaColor100" -C 100
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultSigmaColor120" -C 120
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultSigmaColor140" -C 140
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultSigmaColor160" -C 160
blockSize:
#Testing of blockSize
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultBlockSize3" -B 3
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultBlockSize7" -B 7
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultBlockSize11" -B 11
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultBlockSize15" -B 15
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultBlockSize17" -B 17
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultBlockSize21" -B 21
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultBlockSize25" -B 25
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultBlockSize29" -B 29
tConstant:
#Testing of adaptive threshold constant
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultThresholdConstant1" -T 1
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultThresholdConstant2" -T 2
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultThresholdConstant3" -T 3
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultThresholdConstant5" -T 5
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultThresholdConstant6" -T 6
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultThresholdConstant7" -T 7
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultThresholdConstant8" -T 8
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultThresholdConstant10" -T 10

    
