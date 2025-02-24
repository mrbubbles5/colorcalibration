.PHONY: testing createEnvironment loadPackage sigmaSpace sigmaColor blockSize tConstant compilePythonBin run evaluate compile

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
	nohup make -j 3 sigmaSpace blockSize tConstant > testing.log 2>&1 &

optimalParameters:
	make createEnvironment
	conda run -n colorcalibration --no-capture-output make loadPackage
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultOptimalParamters" -S 160 -C 140 -B 25 -T 1

sigmaSpace:
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultSigmaSpace10" -S 10 >> sigmaSpace.log 2>&1
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultSigmaSpace30" -S 30 >> sigmaSpace.log 2>&1
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultSigmaSpace50" -S 50 >> sigmaSpace.log 2>&1
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultSigmaSpace70" -S 70 >> sigmaSpace.log 2>&1
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultSigmaSpace100" -S 100 >> sigmaSpace.log 2>&1
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultSigmaSpace120" -S 120 >> sigmaSpace.log 2>&1
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultSigmaSpace140" -S 140 >> sigmaSpace.log 2>&1
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultSigmaSpace160" -S 160 >> sigmaSpace.log 2>&1

sigmaColor:
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultSigmaColor10" -C 10 >> sigmaColor.log 2>&1
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultSigmaColor30" -C 30 >> sigmaColor.log 2>&1
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultSigmaColor50" -C 50 >> sigmaColor.log 2>&1
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultSigmaColor70" -C 70 >> sigmaColor.log 2>&1
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultSigmaColor100" -C 100 >> sigmaColor.log 2>&1
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultSigmaColor120" -C 120 >> sigmaColor.log 2>&1
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultSigmaColor140" -C 140 >> sigmaColor.log 2>&1
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultSigmaColor160" -C 160 >> sigmaColor.log 2>&1

blockSize:
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultBlockSize3" -B 3 >> blockSize.log 2>&1
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultBlockSize7" -B 7 >> blockSize.log 2>&1
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultBlockSize11" -B 11 >> blockSize.log 2>&1
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultBlockSize15" -B 15 >> blockSize.log 2>&1
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultBlockSize17" -B 17 >> blockSize.log 2>&1
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultBlockSize21" -B 21 >> blockSize.log 2>&1
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultBlockSize25" -B 25 >> blockSize.log 2>&1
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultBlockSize29" -B 29 >> blockSize.log 2>&1

tConstant:
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultThresholdConstant1" -T 1 >> tConstant.log 2>&1
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultThresholdConstant2" -T 2 >> tConstant.log 2>&1
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultThresholdConstant3" -T 3 >> tConstant.log 2>&1
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultThresholdConstant5" -T 5 >> tConstant.log 2>&1
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultThresholdConstant6" -T 6 >> tConstant.log 2>&1
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultThresholdConstant7" -T 7 >> tConstant.log 2>&1
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultThresholdConstant8" -T 8 >> tConstant.log 2>&1
	conda run -n colorcalibration --no-capture-output python src/Main.py -d "../resultThresholdConstant10" -T 10 >> tConstant.log 2>&1

































































    
