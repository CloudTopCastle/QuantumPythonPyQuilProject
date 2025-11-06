# ENV set up

1. Download anaconda, I did full Anaconda, I figure miniconda will work as well
2. Like before create a folder for your project

3. do conda create --name nameforyourenv
4. do conda activate nameforyourenv
5. do conda install -c conda-forge pyquil

6. Follow the previous enviroment set up, ################################################
Download Forest SDK
https://qcs.rigetti.com/sdk-downloads

Double click file and go through setup wizard
I recommend creating another empty folder inside the project folder 
and set that as the destination folder

Go back to the command line within the project folder 
and check the versions of quilc and qvm
quilc --version
qvm --version

Start the compiler
quilc -P -S

Create another command line prompt and use this command to start the server
qvm -S


Before running any code using pyquil, you'll need the compiler and server running.

########################################################################################

After this is done you can pull this repo into your project folder and use it from there

If you are using an IDE you have to add the python executable from the conda env as the interpreter for the project

This executable should be at ~\anaconda3\envs\envforpyquill\python.exe

The test file is to make sure the env is ready to go

the main branch will be for the main logic and graphics, all quantum stuff will be in the addingquantum branch untill it is ready to go
and have it figured out.
