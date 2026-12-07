---
title: Scatterplots
parent: Figures
grand_parent: Presentation ## Optional for indexing
mathjax: yes
nav_order: 1
# output:
#   html_document:
#     df_print: paged
has_children: no
---

# Introduction

Scatterplots are a useful tool for visualizing data and the possible relationships present in that data. This introduction contains a brief tutorial on how to implement scatterplots, as well as some basic techniques for formatting them.

## Keep in Mind
* Scatterplots can become cluttered if there are too many datapoints or if datapoints are too large.


## Also Consider
* Scatterplots are not always the best presentation method for data.
  * If the independent variable that is being presented is categorical or discrete, a bar graph might be a better presentation method. A guide to implementing bar graphs can be found [here]({{ "/Presentation/Figures/bar_graphs.html" | relative_url }}).
  * If the goal is to represent distributions of continuous variables, a [histogram]({{ "/Presentation/Figures/histograms.html" | relative_url }}) would be a good option for presentation.

* Additional techniques for formatting scatterplots can by found [here]({{ "/Presentation/Figures/Styling_Scatterplots.html" | relative_url }}).


# Implementations

## Julia

Julia features many packages for plotting, including wrappers for Python and other libraries. We'll focus on the **Gadfly**, which follows R's ggplot2 to a large degree and likewise implements the Grammar of Graphics approach. This way, we'll leverage fundamental notions common to R, Python, and Julia and highlight significant differences.

```julia
# Uncomment the next line to install all the necessary packages
# import Pkg; Pkg.add(["CSV", "DataFrames", "Gadfly"])

using Gadfly, DataFrames, CSV

# Here we download the data set, parse the file with CSV and load into a DataFrame
mtcars = CSV.read(download("https://github.com/LOST-STATS/lost-stats.github.io/raw/source/Data/mtcars.csv"), DataFrame)

# The basic approach is the same for all Grammar of Graphics libraries:
# we provide the underlying dataset as a data frame, specify which columns
# supply values for which attributes (aesthetics), and what kind of geometry
# we want for the graphical representation
plot(mtcars, x = :wt, y = :mpg, Geom.point)

```
![Julia Basic Scatterplot](Images/Scatterplots/gadfly_basic_scatterplot.svg)

We can provide custom labels for the axis and the title of our plot:
```julia
plot(mtcars, x = :wt, y = :mpg, Geom.point, Guide.xlabel("Weight"), Guide.ylabel("Miles Per Gallon"), Guide.title("Car MPG by Weight"))
```
![Julia Scatterplot with Title and Axis Labels](Images/Scatterplots/gadfly_scatter_titles.svg)

In Gadfly, attributes like size and color come from two sources. Default values come from the Theme of the plot, and we can override values from the default Theme in a plot-specific custom Theme. This is handy for attributes that stay the same for all data points, for instance, constant size and color for all the points on a graph, as in the following example. Moreover, we can reuse the same Theme across several plots to achieve visual consistency. However, in the following example we employ the second option: setting size and color as part of aesthetics, alongside the x and y axis. Aesthetics offer a more flexible option because the values can change from one data point to the next, as demonstrated by x and y attributes. As long as we don't want to vary the values in this example, we supply arrays containing single element, which will be recycled across all the points. We have to wrap the value in an array; otherwise, it will be interpreted as the name of a column in the data frame.
```julia
plot(mtcars, x = :wt, y = :mpg, size = [5pt], color = [colorant"blue"], Geom.point, Guide.xlabel("Weight"), Guide.ylabel("Miles Per Gallon"), Guide.title("Car MPG by Weight"))
```
![Julia Scatterplot with Large Blue Points](Images/Scatterplots/gadfly_scatter_size_color.svg)

To add textual labels to the points in the plot, first of all we need to provide the aesthetics attribute `label`, which tells what actual label every data point should have. Notice that label values must be strings; thus, we apply conversion to the `hp` column beforehand. Then we tell Gadfly to display the labels with the `Geom.label` constructor, and set the label text colors with a custom `Theme` override. Also notice that the order of `Geom.label` and `Geom.point` determines which one renders on top.
```julia
plot(mtcars, x = :wt, y = :mpg, label = string.(mtcars[!, :hp]), size = [1pt], color = [colorant"blue"], Geom.label(position=:centered, hide_overlaps=false), Geom.point, Guide.xlabel("Weight"), Guide.ylabel("Miles Per Gallon"), Guide.title("Car MPG by Weight"), Theme(point_label_color = colorant"red"))
```
![Scatterplot with Labels Points](Images/Scatterplots/gadfly_scatter_labels.svg)


## Python

There are many plotting libraries in Python, covering both *imperative* (specify all of the steps to get the desired outcome) and *declarative* (specify the desired outcome without the steps) approaches. Imperative plotting gives more control and some people may find each step clearer to read, but it can also be fiddly and cumbersome, especially with simple plots. Declarative plotting trades away control in favour of tried and tested processes that can quickly produce standardised charts, but the specialised syntax can be a barrier for newcomers.

The code below shows examples of scatterplots using both methods using the declarative library [**seaborn**](https://seaborn.pydata.org/index.html), drawing from the packages' website. For imperative scatter plots, use [**matplotlib**](https://matplotlib.org/3.3.0/index.html). As usual with Python, you may need to install seaborn using `pip install seaborn` or `conda install seaborn` on the command line.

```python
import seaborn as sns

# Load the tips dataset
df = sns.load_dataset("tips")

# Plot the data. hue sets the colour of points.
# alpha sets the transparency of points. There
# are various other keyword arguments to add other
# dimensions of information too, eg size.
sns.scatterplot(data=df,
                x="total_bill",
                y="tip",
                alpha=.8,
                hue='time').set_title('Tips data', loc='right')

```

This results in:

![seaborn_scatterplot](Images/Scatterplots/seaborn_scatter.png)


Alternatively, you can also use the seaborn.objects library which is more built around the grammar of graphics, by layering objects.
```python
import seaborn.objects as so
from seaborn import load_dataset

# Load the tips dataset
df = load_dataset("tips")

"""
Below we'll make a simple scatter plot with a linear trendline fit to the
scatter using seaborn.objects

Comments are provided on each line to help call out what each line is doing
"""

# Initialize the plot instance
plot = (so.Plot(data=df, x='total_bill', y='tip', color='time') #General aesthetic variables
        .add(so.Dots(pointsize=5)) # Layer dots (scatter) aesthetic with size 5 for the dots
        .add(so.Line(), so.PolyFit(order=1)) # Layer a trendline with order 1 (linear)
        .label(title='Total Bill Due vs Tip Amount (by Time)', # Manually set the labels
               x='Total Bill Due (in dollars)',
               y='Tip Amount (in dollars)',
               color='Time')
        .theme({"axes.facecolor": "w"}) # Remove spines and make the entire chart area white
    )


plot.plot() #Call the plot
```
This results in:

![seaborn_objects_dotplot](Images/Scatterplots/seaborn_objects_scatter.png)



## R
In R, one of the best tools for creating scatterplots is the function `ggplot()`, found in the `ggplot2` package. For this demonstration, we will also be using a dataset already built in to R called `mtcars`.

To begin we will need to make sure we install and load `ggplot2` as well as any other packages that are useful.

```r?example=ggplot
#install and load necessary packages
library(ggplot2)

#load the dataset
data(mtcars)
```

Next, we will use `ggplot()`, `aes()`, and `geom_point()` in order to create a basic scatterplot. For this plot, we will put car weight on the x-axis and miles-per-gallon on the y-axis.

```r?example=ggplot
#assign the mtcars dataset to the plot and set each axis
ggplot(data = mtcars,aes(x=wt,y=mpg)) +
#create points on the plot for each observation
  geom_point()
```
![Basic Scatterplot](Images/Scatterplots/basic_scatterplot.png)

It is important to remember to include the + after each line when creating a plot using `ggplot()`. This + tells R that the lines of code belong together and omitting it will lead to our plot not having important parts.


Labelling is also an important task. In order to give our scatterplot axis labels and title, we will use the `labs()` function, in conjunction with our previous code. Don't forget your +'s!

```r?example=ggplot
#assign our dataset and variables of interest to the plot
ggplot(data = mtcars, aes(x = wt, y = mpg)) +
  #create the points
  geom_point() +
  #create axis labels and a title
  labs(x = "Weight", y = "Miles Per Gallon",
       title = "Car MPG by Weight")
```
![Scatterplot with Title and Axis Labels](Images/Scatterplots/scatter_titles.png)

That is starting to look better, but our graph could still use a little variety to it. Next, we will learn how to change the size and color of our plot points.

* To change the size of the points in our scatterplot, we need to use the option `size`. The default size of points in `ggplot` is 1.5. We're going to make the points 4, just in case someone is having trouble seeing them.
* To change the color of our points, we will use `color`. In this example we will make our points blue.

```r?example=ggplot
#assign our dataset and variables of interest
ggplot(data = mtcars, aes(x =wt, y = mpg)) +
  #create points and tell ggplot we want them to be size 4 and blue
  geom_point(size = 4, color = "blue") +
  #don't forget the labels
  labs(x = "Weight", y = "Miles Per Gallon",
       title = "Car MPG by Weight")
```
![Scatterplot with Large Blue Points](Images/Scatterplots/scatter_size_color.png)

Finally, lets label our points. We can do this by adding a new element to our plot, `geom_text()`. For this example we will label the points on our plot with their horse power. This will allow us to see how horsepower is related to weight and miles-per-gallon. We are also going to set the size of our points to 0.5 to avoid cluttering the scatterplot too much. Just like we can change the color of our points, we can change the color of the labels we put on them. We'll make them red in this example, but feel free to choose another color.

```r?example=ggplot
#assign our dataset and variables of interest
ggplot(data = mtcars, aes(x =wt, y = mpg)) +
  #create points and tell ggplot we want them to be size 0.5 and blue
  geom_point(size = 0.5, color = 'blue') +
  #add the labels for our points
  geom_text(label = mtcars$hp, color = 'red')
  #don't forget the labels
  labs(x = "Weight", y = "Miles Per Gallon",
       title = "Car MPG by Weight")
```
![Scatterplot with Labels Points](Images/Scatterplots/scatter_labels.png)

Congrats! You're well on your way to becoming a scatterplot master! Don't forget to check out the LOST page on [styling scatterplots]({{ "/Presentation/Figures/Styling_Scatterplots.html" | relative_url }}) if you would like to learn more.
