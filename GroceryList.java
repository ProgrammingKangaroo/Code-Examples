import java.util.*;
import java.util.Scanner;

/** JAVADOC
 * This class is made to store 6 grocery items in a size n String array, 
 * the grocery items are taken from the user input and printed out.
 *  Duplicates will print out an error message.
 * This class was made for a Java Programming Assignment
 * Made by Brayden Mcmillen
 * In Progress
 * Made November 12, 2025
 */

public class GroceryList {

	public static void main(String[] args) {

		//asking user input for number of grocery items
		 try (Scanner scanner = new Scanner(System.in)) {
        System.out.println("How many grocery items would you like? ");
        
        //declaring user input as number of grocery items
        int listSize = scanner.nextInt();
        
        scanner.nextLine(); 
       
        String[] groceryList = new String[listSize];
        
            int i = 0;
            
            
           //declaring input of set grocery items
            System.out.println("Please enter " + groceryList.length + " Grocery items");

            //looping for input of grocery items
            while (i < groceryList.length) {
                System.out.println("Enter grocery item: ");
                String newItem = scanner.nextLine();
                
                groceryList[i] = newItem; 
                
                i++;

               // Current list of grocery items
                System.out.println("Item added. Total items in list: " + i);
            }
            System.out.println();
            
            
           // Final grocery list with all grocery items
            System.out.println("Your Grocery List ");
            for (String item : groceryList) {
                System.out.println(item);
            }
        }
}
}
