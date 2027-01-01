(function(){function bad(t){return t&&t.closest&&t.closest('img,picture,svg,video,canvas,.cm,.case .cm,[style*="background-image"]')}
document.addEventListener('contextmenu',function(e){if(bad(e.target))e.preventDefault()},true);
document.addEventListener('dragstart',function(e){if(bad(e.target))e.preventDefault()},true);})();
