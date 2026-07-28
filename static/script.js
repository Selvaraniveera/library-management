function searchBook(){

    let input=document.getElementById("search");

    let filter=input.value.toLowerCase();


    let table=document.querySelector("table");

    let rows=table.getElementsByTagName("tr");



    for(let i=1;i<rows.length;i++){


        let text=rows[i].innerText.toLowerCase();


        if(text.includes(filter)){

            rows[i].style.display="";

        }

        else{

            rows[i].style.display="none";

        }

    }

}