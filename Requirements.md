I want a Python command line program that will scan a directory to find files associated with an astrophotography project.
The top level directory will contain a folder called Data.  
The data folder will contain subfolders for each night of data collection, named in the format NIGHT_2026-06-21.
Those folders will contsin a folder called LIGHT.
Within the LIGHT folder files will be named like "2026-06-10_03-01-05_L_RMS_7.78_HFR_1.84_ECC_0.77_FWHM_5.78_Stars_479_100_120.00s_-10.00C_0202.fits".
With the filename there will be a letter for the filter that was used (L, R, G, B, S, H & O).
There will also be a part of the filename that indicates the length of the exposure in seconds (e.g., 120.00s).
The output should be a pretty summary of each filter and how many files and how many minutes of exposure time there are for each filter. The output should be sorted by filter and then by date. The date should be extracted from the filename and displayed in the format.

## Clarifying Questions

1. What exact date format should be displayed in the final summary?
Filter | Date | Number of Files | Total Exposure Time (minutes)
L | 2026-06-10 | 5 | 600.00
L | 2026-06-11 | 3 | 360.00
L | Total | 8 | 960.00
R | 2026-06-10 | 4 | 480.00
...

2. Should the summary include only files under `Data/**/LIGHT`, or should it scan the whole tree and pick up matching files anywhere?
Only files under `Data/**/LIGHT` should be included in the summary.
3. Should exposure time be summed per filter per date, or should the output also include a grand total per filter across all dates?
The output should include both the total per filter per date and a grand total per filter across all dates.
4. When you say sorted by filter and then by date, do you want one section per filter with dates underneath it, or a single table sorted by those two keys?
A single table sorted by filter and then by date would be ideal for easy reading and comparison.
5. Should files that do not match the expected filename pattern be ignored, or should the program report them as warnings?
Ignore files that do not match the expected filename pattern. The program should focus on processing only the correctly formatted files to ensure accurate summaries.
6. Should the tool accept the top-level directory as a required command-line argument, or should it default to the current working directory?
The tool should accept the top-level directory as a required command-line argument to allow flexibility in specifying the location of the data. If no argument is provided, it can default to the current working directory.
