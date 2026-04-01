from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
from .tools.video_tools import download_pexels_video, generate_voiceover, merge_video_audio


@CrewBase
class YoutubeAutomationCrew():
    """W pełni darmowa załoga do YouTube Shorts"""

    # Ładuje pliki YAML, które przed chwilą stworzyłeś
    agents_config = 'config/agents.yaml'
    tasks_config = 'config/tasks.yaml'

    @agent
    def researcher(self) -> Agent:
        return Agent(config=self.agents_config['researcher'], verbose=True)

    @agent
    def scripter(self) -> Agent:
        return Agent(config=self.agents_config['scripter'], verbose=True)

    @agent
    def producer(self) -> Agent:
        return Agent(
            config=self.agents_config['producer'], 
            verbose=True,
            tools=[download_pexels_video, generate_voiceover, merge_video_audio] # <-- Tu dodaliśmy narzędzia!
        )

    @agent
    def social_manager(self) -> Agent:
        return Agent(config=self.agents_config['social_manager'], verbose=True)

    @task
    def research_task(self) -> Task:
        return Task(config=self.tasks_config['research_task'])

    @task
    def script_task(self) -> Task:
        return Task(config=self.tasks_config['script_task'])

    @task
    def production_task(self) -> Task:
        return Task(config=self.tasks_config['production_task'])

    @task
    def metadata_task(self) -> Task:
        return Task(config=self.tasks_config['metadata_task'], output_file='output/youtube_dane.txt')

    @crew
    def crew(self) -> Crew:
        """Tworzy załogę i ustala proces sekwencyjny (jeden po drugim)"""
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True
        )