$(document).ready(function () {
  // Listen for route changes

  
    // custom logic here
    //console.log('Route changed:', route);
  
    //Check if we are inside a workspace page cause we want to hide the page actions just for those pages 
    //Check the current route to determine the page or workspace
    var currentRoute = frappe.get_route();
    var currentPage = currentRoute[0];
    //window.alert(currentPage)
    
    // Check if the current route is a workspace page
    // if (currentPage === 'Workspaces') {
     
  
        
        // Add a CSS rule to hide the navbar and the page actions
        var css = '<style type="text/css"> .page-actions { display: none; } </style>';
        
        //var css = '<style type="text/css"> .search-bar { display: none; } button[data-label="Create%20Workspace"] { display: none; }  button[data-label="Edit"] { display: none; }</style>';
    
      
    //  }
    
    $('head').append(css);
  
    });

  
