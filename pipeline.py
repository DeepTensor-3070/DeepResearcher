from agents import build_search_agent, build_scraper_agent, writer_chain, critic_chain


def run_research_pipeline(topic: str) -> dict:
    state = {}

    # search agent working
    print("\n" + " = " * 50)
    print("SEARCHING FOR RECENT ARTICLES...")
    print("=" * 50)

    search_agent = build_search_agent()
    search_result = search_agent.invoke(
        {
            "messages": [
                ("user", f"Find recent, reliable and detailed information on: {topic}")
            ]
        }
    )

    state["search_result"] = search_result["messages"][-1].content

    print("\n search result", state["search_result"])

    # reader agent
    print("\n" + " =" * 50)
    print("step 2 - Reader agent is scraping top resources ...")
    print("=" * 50)

    reader_agent = build_scraper_agent()
    reader_result = reader_agent.invoke(
        {
            "messages": [
                (
                    "user",
                    f"Based on the following search results about '{topic}', "
                    f"pick the most relevant URL and scrape it for deeper content.\n\n"
                    f"Search Results:\n{state['search_result'][:800]}",
                )
            ]
        }
    )

    state["scraped_content"] = reader_result["messages"][-1].content
    print("\nScraped Content:", state["scraped_content"])

    # writer agent
    print("\n" + " =" * 50)
    print("step 3 - Writer agent is writing your report...")
    print("=" * 50)

    research_combined = (
        f"SEARCH RESULTS : \n {state['search_result']} \n\n"
        f"DETAILED SCRAPED CONTENT : \n {state['scraped_content']}"
    )

    state["report"] = writer_chain.invoke(
        {"topic": topic, "research": research_combined}
    )

    print("\n Final Report\n", state["report"])

    # critic agent
    print("\n" + " =" * 50)
    print("step 4 - Critic agent is reviewing your report...")
    print("=" * 50)

    state["feedback"] = critic_chain.invoke({"report": state["report"]})

    print("\n critic report \n", state["feedback"])

    return state


if __name__ == "__main__":
    topic = input("Enter research topic: ")
    run_research_pipeline(topic)
